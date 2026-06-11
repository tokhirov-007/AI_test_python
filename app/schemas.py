from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel


class StudentCreate(BaseModel):
    full_name: str
    phone: Optional[str] = None
    birth_date: Optional[date] = None


class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    birth_date: Optional[date] = None


class StudentResponse(BaseModel):
    id: int
    full_name: str
    phone: Optional[str]
    birth_date: Optional[date]
    created_at: datetime

    class Config:
        from_attributes = True


class TeacherCreate(BaseModel):
    full_name: str
    specialization: Optional[str] = None
    phone: Optional[str] = None


class TeacherUpdate(BaseModel):
    full_name: Optional[str] = None
    specialization: Optional[str] = None
    phone: Optional[str] = None


class TeacherResponse(BaseModel):
    id: int
    full_name: str
    specialization: Optional[str]
    phone: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


GroupStatus = Literal["active", "completed"]


class GroupCreate(BaseModel):
    name: str
    teacher_id: Optional[int] = None
    start_date: Optional[date] = None
    status: GroupStatus = "active"


class GroupUpdate(BaseModel):
    name: Optional[str] = None
    teacher_id: Optional[int] = None
    start_date: Optional[date] = None
    status: Optional[GroupStatus] = None


class GroupResponse(BaseModel):
    id: int
    name: str
    teacher_id: Optional[int]
    start_date: Optional[date]
    status: GroupStatus
    created_at: datetime

    class Config:
        from_attributes = True


GroupStudentStatus = Literal["active", "inactive"]


class GroupStudentCreate(BaseModel):
    student_id: int
    status: GroupStudentStatus = "active"


class GroupStudentResponse(BaseModel):
    id: int
    group_id: int
    student_id: int
    joined_at: datetime
    status: GroupStudentStatus

    class Config:
        from_attributes = True


AttendanceStatus = Literal["present", "absent", "late"]


class AttendanceCreate(BaseModel):
    group_student_id: int
    date: date
    status: AttendanceStatus


class AttendanceUpdate(BaseModel):
    date: Optional[date] = None
    status: Optional[AttendanceStatus] = None


class AttendanceResponse(BaseModel):
    id: int
    group_student_id: int
    date: date
    status: AttendanceStatus
    created_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str
