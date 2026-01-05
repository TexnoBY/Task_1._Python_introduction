from app.database.interfaces.sql_generator import ISQLGenerator, T


class PydanticSQLGenerator(ISQLGenerator[T]):
    def generate_insert_sql(self, model: T, table_name: str) -> str:
        columns = ', '.join(model.model_fields.keys())
        placeholders = ', '.join(['%s'] * len(model.model_fields))
        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders}) ON CONFLICT (id) DO NOTHING"
        return sql
