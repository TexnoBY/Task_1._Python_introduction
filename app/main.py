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


async def run_application(output_format: str, students_file: Optional[str], rooms_file: Optional[str]):
    try:
        data_dir = Path("data")
        students_data = load_json_data(str(data_dir / "students.json"))
        rooms_data = load_json_data(str(data_dir / "rooms.json"))

        logger.info("Начало загрузки данных в базу данных")
        
        try:
            conn = await get_db_connection()
            async with UnitOfWork(conn) as uow:
                logger.info(f"Загрузка {len(rooms_data)} комнат")
                rooms_models = [Room(**room_data) for room_data in rooms_data]
                await uow.rooms.bulk_insert(rooms_models)
                logger.info(f"Успешно загружено {len(rooms_models)} комнат")

                logger.info(f"Загрузка {len(students_data)} студентов")
                students_models = [Student(**student_data) for student_data in students_data]
                await uow.students.bulk_insert(students_models)
                logger.info(f"Успешно загружено {len(students_models)} студентов")
                    
        except Exception as db_error:
            logger.error(f"Ошибка при загрузке данных в базу данных: {db_error}")
            raise


        logger.info("Выполнение аналитических запросов...")

        #TODO Future improvement - add gather
        try:
            conn = await get_db_connection()
            from app.repository.analytics_context import AnalyticsContext
            async with AnalyticsContext(conn) as analytics:
                
                # Запрос 1: Комнаты с количеством студентов
                try:
                    rooms_with_students = await analytics.get_rooms_with_student_count()
                    file_path = f"output/rooms_with_student_count.{output_format}"
                    save_to_file([room.model_dump() for room in rooms_with_students], file_path, output_format)
                    logger.info(f"Сохранено {len(rooms_with_students)} записей в {file_path}")
                except Exception as e:
                    logger.error(f"Ошибка в запросе rooms_with_student_count: {e}")
                
                # Запрос 2: 5 комнат с минимальным средним возрастом
                try:
                    rooms_with_lowest_age = await analytics.get_5_rooms_with_lowest_avg_age()
                    file_path = f"output/rooms_with_lowest_avg_age.{output_format}"
                    save_to_file([room.model_dump() for room in rooms_with_lowest_age], file_path, output_format)
                    logger.info(f"Сохранено {len(rooms_with_lowest_age)} записей в {file_path}")
                except Exception as e:
                    logger.error(f"Ошибка в запросе rooms_with_lowest_avg_age: {e}")
                
                # Запрос 3: 5 комнат с максимальной разницей возраста
                try:
                    rooms_with_max_age_diff = await analytics.get_5_rooms_with_max_age_diff()
                    file_path = f"output/rooms_with_max_age_diff.{output_format}"
                    save_to_file([room.model_dump() for room in rooms_with_max_age_diff], file_path, output_format)
                    logger.info(f"Сохранено {len(rooms_with_max_age_diff)} записей в {file_path}")
                except Exception as e:
                    logger.error(f"Ошибка в запросе rooms_with_max_age_diff: {e}")
                
                # Запрос 4: Комнаты со студентами разного пола
                try:
                    rooms_with_mixed_sex = await analytics.get_rooms_with_diff_sex()
                    file_path = f"output/rooms_with_mixed_sex.{output_format}"
                    save_to_file([room.model_dump() for room in rooms_with_mixed_sex], file_path, output_format)
                    logger.info(f"Сохранено {len(rooms_with_mixed_sex)} записей в {file_path}")
                except Exception as e:
                    logger.error(f"Ошибка в запросе rooms_with_mixed_sex: {e}")
                    
        except Exception as conn_error:
            logger.error(f"Ошибка подключения к БД для аналитики: {conn_error}")
            raise
        
        logger.info("Приложение успешно завершено")
        
    except Exception as e:
        logger.error(f"Ошибка при выполнении приложения: {e}")
        raise