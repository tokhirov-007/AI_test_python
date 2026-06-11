from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Attendance, GroupStudent
from app.schemas import AttendanceCreate, AttendanceUpdate, AttendanceResponse

router = APIRouter()


@router.get("/", response_model=list[AttendanceResponse])
def get_attendance(skip: int = 0, limit: int = 100,
                   db: Session = Depends(get_db)):
    return db.query(Attendance).offset(skip).limit(limit).all()


@router.get("/{record_id}", response_model=AttendanceResponse)
def get_attendance_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(Attendance).filter(Attendance.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404,
                            detail="Attendance record not found")
    return record


@router.post("/", response_model=AttendanceResponse, status_code=201)
def create_attendance(data: AttendanceCreate, db: Session = Depends(get_db)):
    # проверяем что group_student запись существует
    gs = db.query(GroupStudent).filter(
        GroupStudent.id == data.group_student_id
    ).first()
    if not gs:
        raise HTTPException(status_code=404,
                            detail="GroupStudent record not found")

    record = Attendance(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/{record_id}", response_model=AttendanceResponse)
def update_attendance(record_id: int, data: AttendanceUpdate,
                      db: Session = Depends(get_db)):
    record = db.query(Attendance).filter(Attendance.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404,
                            detail="Attendance record not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}")
def delete_attendance(record_id: int, db: Session = Depends(get_db)):
    record = db.query(Attendance).filter(Attendance.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404,
                            detail="Attendance record not found")
    db.delete(record)
    db.commit()
    return {"detail": "Attendance record deleted"}
