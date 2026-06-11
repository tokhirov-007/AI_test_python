from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Group, GroupStudent, Student
from app.schemas import (
    GroupCreate, GroupUpdate, GroupResponse,
    GroupStudentCreate, GroupStudentResponse,
)

router = APIRouter()


@router.get("/", response_model=list[GroupResponse])
def get_groups(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Group).offset(skip).limit(limit).all()


@router.get("/{group_id}", response_model=GroupResponse)
def get_group(group_id: int, db: Session = Depends(get_db)):
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


@router.post("/", response_model=GroupResponse, status_code=201)
def create_group(data: GroupCreate, db: Session = Depends(get_db)):
    group = Group(**data.model_dump())
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


@router.put("/{group_id}", response_model=GroupResponse)
def update_group(group_id: int, data: GroupUpdate,
                 db: Session = Depends(get_db)):
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(group, key, value)

    db.commit()
    db.refresh(group)
    return group


@router.delete("/{group_id}")
def delete_group(group_id: int, db: Session = Depends(get_db)):
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    db.delete(group)
    db.commit()
    return {"detail": "Group deleted successfully"}


# -- Управление студентами в группе --

@router.get("/{group_id}/students", response_model=list[GroupStudentResponse])
def get_group_students(group_id: int, db: Session = Depends(get_db)):
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    return group.student_links


@router.post("/{group_id}/students", response_model=GroupStudentResponse,
             status_code=201)
def add_student_to_group(group_id: int, data: GroupStudentCreate,
                         db: Session = Depends(get_db)):
    # проверяем что группа и студент существуют
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    student = db.query(Student).filter(Student.id == data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # проверяем что студент еще не в группе
    existing = db.query(GroupStudent).filter(
        GroupStudent.group_id == group_id,
        GroupStudent.student_id == data.student_id
    ).first()
    if existing:
        raise HTTPException(status_code=400,
                            detail="Student already in this group")

    link = GroupStudent(group_id=group_id, **data.model_dump())
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


@router.delete("/{group_id}/students/{student_id}")
def remove_student_from_group(group_id: int, student_id: int,
                              db: Session = Depends(get_db)):
    link = db.query(GroupStudent).filter(
        GroupStudent.group_id == group_id,
        GroupStudent.student_id == student_id
    ).first()
    if not link:
        raise HTTPException(status_code=404,
                            detail="Student not found in this group")
    db.delete(link)
    db.commit()
    return {"detail": "Student removed from group"}
