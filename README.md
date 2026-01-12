# Запуск приложения через Docker Compose

## Параметры запуска
Приложение принимает 3 параметра:
- `--format {json,xml}` - Формат вывода результатов (по умолчанию: json)
- `--students-file PATH` - Путь к JSON файлу со студентами
- `--rooms-file PATH` - Путь к JSON файлу с комнатами

## Команда запуска

```bash
docker-compose run --rm app python cli/main.py --format json --students-file data/students.json --rooms-file data/rooms.json
```

## Примеры использования

### JSON формат
```bash
docker-compose run --rm app python cli/main.py --format json --students-file data/students.json --rooms-file data/rooms.json
```

### XML формат
```bash
docker-compose run --rm app python cli/main.py --format xml --students-file data/students.json --rooms-file data/rooms.json
```