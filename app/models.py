from datetime import datetime, date

from sqlalchemy import (
    Column, Integer, String, Date, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship

from app.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(20), nullable=True)
    birth_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    group_links = relationship("GroupStudent", back_populates="student",
                               cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Student {self.full_name}>"


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    specialization = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    groups = relationship("Group", back_populates="teacher")

    def __repr__(self):
        return f"<Teacher {self.full_name}>"


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    start_date = Column(Date, nullable=True)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)

    teacher = relationship("Teacher", back_populates="groups")
    student_links = relationship("GroupStudent", back_populates="group",
                                 cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Group {self.name}>"


class GroupStudent(Base):
    __tablename__ = "group_students"

    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="active")

    group = relationship("Group", back_populates="student_links")
    student = relationship("Student", back_populates="group_links")
    attendances = relationship("Attendance", back_populates="group_student",
                               cascade="all, delete-orphan")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    group_student_id = Column(Integer, ForeignKey("group_students.id"),
                              nullable=False)
    date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False)  # present / absent / late
    created_at = Column(DateTime, default=datetime.utcnow)

    group_student = relationship("GroupStudent", back_populates="attendances")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(20), nullable=False)   # user / assistant
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
