import asyncio
import logging
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(project_root))

from app.database.connection_factory import DatabaseConnectionFactory
from app.data_importer.interfaces.data_import_service import IDataImportService
from app.analytics.factories.analytics_service_factory import AnalyticsServiceFactory
from app.file.writers.json_file_writer import JsonFileWriter
from app.file.writers.xml_file_writer import XmlFileWriter
from app.di.config import Container

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def run_application(
    output_format: str = 'json',
    students_file: str = None,
    rooms_file: str = None
):
    """
    Основная функция приложения для импорта данных и выполнения аналитических запросов
    """
    try:
        logger.info("Starting application...")
        
        container = Container
        connection_factory = container.resolve("ConnectionFactory")
        file_service = container.resolve("FileService")
        
        if not connection_factory or not file_service:
            logger.error("Database connection or file service not available")
            raise Exception("Services not initialized properly")

        logger.info("Importing data...")
        data_import_service = container.resolve(IDataImportService)
        
        await data_import_service.load_initial_data(rooms_file, students_file)

        logger.info("Running analytics queries...")

        async with (await connection_factory.create_readonly_connection()) as conn:
            analytics_service = AnalyticsServiceFactory.create(
                connection=conn,
                sql_directory="sql"
            )

            rooms_with_students = await analytics_service.get_rooms_with_student_count()
            rooms_with_lowest_age = await analytics_service.get_rooms_with_lowest_avg_age()
            rooms_with_max_age_diff = await analytics_service.get_rooms_with_max_age_diff()
            rooms_with_mixed_sex = await analytics_service.get_rooms_with_mixed_sex()

        logger.info("Saving results...")

        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        if output_format == 'json':
            writer = JsonFileWriter()
            extension = 'json'
        else:
            writer = XmlFileWriter()
            extension = 'xml'

        await writer.write(
            str(output_dir / f"rooms_with_student_count.{extension}"),
            [room.model_dump() for room in rooms_with_students]
        )
        
        await writer.write(
            str(output_dir / f"rooms_with_lowest_avg_age.{extension}"),
            [room.model_dump() for room in rooms_with_lowest_age]
        )
        
        await writer.write(
            str(output_dir / f"rooms_with_max_age_diff.{extension}"),
            [room.model_dump() for room in rooms_with_max_age_diff]
        )
        
        await writer.write(
            str(output_dir / f"rooms_with_mixed_sex.{extension}"),
            [room.model_dump() for room in rooms_with_mixed_sex]
        )
        
        logger.info("Application completed successfully!")
        
    except Exception as e:
        logger.error(f"Application failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(run_application())