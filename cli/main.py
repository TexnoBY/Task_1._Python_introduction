import asyncio
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
     from app.main import run_application
except ImportError:
     print("Модуль app.main")
     sys.exit(1)


def print_usage():
    usage = """
Использование: python cli/main.py [опции]

Опции:
  --format {json,xml}     Формат вывода результатов (по умолчанию: json)
  --students-file PATH    Путь к файлу для результатов по студентам
  --rooms-file PATH       Путь к файлу для результатов по комнатам

Примеры:
  python cli/main.py --format json --students-file students.json --rooms-file rooms.json
  python cli/main.py --format xml --students-file results/students.xml --rooms-file results/rooms.xml
"""
    print(usage)


def main():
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
                print("Формат должен быть 'json' или 'xml'")
                sys.exit(1)
            i += 2
        elif arg == '--students-file' and i + 1 < len(args):
            params['students_file'] = args[i + 1]
            i += 2
        elif arg == '--rooms-file' and i + 1 < len(args):
            params['rooms_file'] = args[i + 1]
            i += 2
        else:
            print(f"Неизвестный аргумент: {arg}")
            print_usage()
            sys.exit(1)
    
    if not params['students_file'] or not params['rooms_file']:
        print("Укажите файлы с данными (--students-file и --rooms-file)")
        print_usage()
        sys.exit(1)
    
    try:
        print(f"Запуск приложения с параметрами:")
        print(f"   Формат: {params['output_format']}")
        if params['students_file']:
            print(f"   Файл студентов: {params['students_file']}")
        if params['rooms_file']:
            print(f"   Файл комнат: {params['rooms_file']}")
        print()

        asyncio.run(run_application(**params))

        print("Приложение успешно выполнено")
        
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()