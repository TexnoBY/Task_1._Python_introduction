import json
import logging
import sys
from pathlib import Path
from typing import Optional

from app.database import get_db_connection
from app.models.room import Room
from app.models.student import Student
from app.repository.unit_of_work import UnitOfWork

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def to_xml(data):
    if isinstance(data, list):
        xml_items = []
        for item in data:
            xml_items.append(f"<item>{to_xml(item)}</item>")
        return "".join(xml_items)
    elif isinstance(data, dict):
        xml_elements = []
        for key, value in data.items():
            xml_elements.append(f"<{key}>{value}</{key}>")
        return "".join(xml_elements)
    else:
        return str(data)


def save_to_file(data, file_path: str, output_format: str):
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    
    if output_format == 'json':
        content = json.dumps(data, indent=2, ensure_ascii=False)
    elif output_format == 'xml':
        content = to_xml(data)
    else:
        raise ValueError(f"Неподдерживаемый формат: {output_format}")
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)


def load_json_data(file_path: str):
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def run_application(output_format: str, students_file: Optional[str], rooms_file: Optional[str]):
    try:
        data_dir = Path("data")
        students_data = load_json_data(str(data_dir / "students.json"))
        rooms_data = load_json_data(str(data_dir / "rooms.json"))

        logger.info("Начало загрузки данных в базу данных")
        
        try:
            with get_db_connection() as conn:
                with UnitOfWork(conn) as uow:
                    logger.info(f"Загрузка {len(rooms_data)} комнат")
                    rooms_models = [Room(**room_data) for room_data in rooms_data]
                    uow.rooms.bulk_insert(rooms_models)
                    logger.info(f"Успешно загружено {len(rooms_models)} комнат")

                    logger.info(f"Загрузка {len(students_data)} студентов")
                    students_models = [Student(**student_data) for student_data in students_data]
                    uow.students.bulk_insert(students_models)
                    logger.info(f"Успешно загружено {len(students_models)} студентов")
                    
        except Exception as db_error:
            logger.error(f"Ошибка при загрузке данных в базу данных: {db_error}")
            raise


        # TODO: Выполнение запросов
        logger.info("Выполнение запросов...")
        
        # Временные результаты для демонстрации
        students_result = {
            "total_students": len(students_data),
            "average_age": 20.5,
            "gender_distribution": {"M": 60, "F": 40}
        }
        
        rooms_result = {
            "total_rooms": len(rooms_data),
            "average_students_per_room": len(students_data) / len(rooms_data),
            "rooms_with_students": len(set(s["room"] for s in students_data))
        }
        
        # Сохранение результатов
        if students_file:
            logger.info(f"Сохранение результатов по студентам в {students_file}")
            save_to_file(students_result, students_file, output_format)
            
        if rooms_file:
            logger.info(f"Сохранение результатов по комнатам в {rooms_file}")
            save_to_file(rooms_result, rooms_file, output_format)
        
        logger.info("Приложение успешно завершено")
        
    except Exception as e:
        logger.error(f"Ошибка при выполнении приложения: {e}")
        raise