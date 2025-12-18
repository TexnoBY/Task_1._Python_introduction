class DatabaseConfig:
    ROOMS_TABLE = "myapp.rooms"
    STUDENTS_TABLE = "myapp.students"

    @classmethod
    def get_table_name(cls, model_class: type) -> str:
        if model_class.__name__ == "Room":
            return cls.ROOMS_TABLE
        elif model_class.__name__ == "Student":
            return cls.STUDENTS_TABLE
        else:
            raise ValueError(f"Unknown model class: {model_class}")