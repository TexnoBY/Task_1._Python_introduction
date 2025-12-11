from pydantic import BaseModel


class AnalyticsRoomStudentCount(BaseModel):
    room_name: str
    students_count: int


class AnalyticsRoomAvgAge(BaseModel):
    room_name: str
    avg_age: float

class AnalyticsRoomAgeDiff(BaseModel):
    room_name: str
    age_diff: float

class AnalyticsRoomNameWithMixedSex(BaseModel):
    room_name: str