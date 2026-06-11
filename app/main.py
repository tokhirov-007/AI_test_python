from fastapi import FastAPI
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import engine, Base, get_db
from app.models import Student, Teacher, Group, GroupStudent, Attendance
from app.routers import students, teachers, groups, attendance, ai
from fastapi import Depends

# создаём таблицы при запуске
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Educational CRM", version="1.0.0")

# подключаем роутеры
app.include_router(students.router, prefix="/students", tags=["Students"])
app.include_router(teachers.router, prefix="/teachers", tags=["Teachers"])
app.include_router(groups.router, prefix="/groups", tags=["Groups"])
app.include_router(attendance.router, prefix="/attendance", tags=["Attendance"])
app.include_router(ai.router, prefix="/ai", tags=["AI Assistant"])


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Educational CRM API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/stats", tags=["Statistics"])
def get_stats(db: Session = Depends(get_db)):
    total_students = db.query(Student).count()
    total_teachers = db.query(Teacher).count()
    total_groups = db.query(Group).count()
    active_groups = db.query(Group).filter(Group.status == "active").count()
    total_attendance = db.query(Attendance).count()

    # считаем по статусам посещаемости
    absent_count = db.query(Attendance).filter(
        Attendance.status == "absent"
    ).count()
    present_count = db.query(Attendance).filter(
        Attendance.status == "present"
    ).count()
    late_count = db.query(Attendance).filter(
        Attendance.status == "late"
    ).count()

    return {
        "students": total_students,
        "teachers": total_teachers,
        "groups": {
            "total": total_groups,
            "active": active_groups
        },
        "attendance": {
            "total": total_attendance,
            "present": present_count,
            "absent": absent_count,
            "late": late_count
        }
    }
