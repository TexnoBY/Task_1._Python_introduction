import asyncio
import logging
import sys
import os
from pathlib import Path

logger = logging.getLogger(__name__)

project_root = Path(__file__).parent.parent.resolve()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    from app.main import run_application
except ImportError as e:
    logger.error(f"Import error: {e}")
    sys.exit(1)


def print_usage():
    usage = """
Использование: python cli/main.py [опции]

Опции:
  --format {json,xml}     Формат вывода результатов (по умолчанию: json)
  --students-file PATH    Путь к JSON файлу со студентами
  --rooms-file PATH       Путь к JSON файлу с комнатами

Примеры:
  python cli/main.py --format json --students-file data/students.json --rooms-file data/rooms.json
  python cli/main.py --format xml --students-file data/students.json --rooms-file data/rooms.json
"""
    print(usage)


def main():
    import logging
    logger = logging.getLogger(__name__)
    
    args = sys.argv[1:]
    
    if not args or '--help' in args or '-h' in args:
        print_usage()
        return
    
    params = {
        'output_format': 'json',
        'students_file': None,
        'rooms_file': None
    }

    i = 0
    while i < len(args):
        arg = args[i]
        
        if arg == '--format' and i + 1 < len(args):
            params['output_format'] = args[i + 1]
            if params['output_format'] not in ['json', 'xml']:
                logger.error("Формат должен быть 'json' или 'xml'")
                sys.exit(1)
            i += 2
        elif arg == '--students-file' and i + 1 < len(args):
            params['students_file'] = args[i + 1]
            i += 2
        elif arg == '--rooms-file' and i + 1 < len(args):
            params['rooms_file'] = args[i + 1]
            i += 2
        else:
            logger.error(f"Неизвестный аргумент: {arg}")
            print_usage()
            sys.exit(1)
    
    if not params['students_file'] or not params['rooms_file']:
        logger.error("Укажите файлы с данными (--students-file и --rooms-file)")
        print_usage()
        sys.exit(1)

    try:
        logger.info(f"Запуск приложения с параметрами:")
        logger.info(f"   Формат: {params['output_format']}")
        logger.info(f"   Файл студентов: {params['students_file']}")
        logger.info(f"   Файл комнат: {params['rooms_file']}")
        
        asyncio.run(run_application(**params))
        
        logger.info("Приложение успешно выполнено")
        
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()