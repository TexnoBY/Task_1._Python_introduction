from datetime import datetime
from pydantic import BaseModel


class Student(BaseModel):
    id: int
    name: str
    birthday: datetime
    room: int
    sex: str