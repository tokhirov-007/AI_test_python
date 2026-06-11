import time

from google import genai
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.config import settings
from app.models import (
    Student, Teacher, Group, GroupStudent, Attendance, ChatMessage
)

client = genai.Client(api_key=settings.GEMINI_API_KEY)

# если модель недоступна или занята — пробуем следующую
GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]

SYSTEM_PROMPT = """You are an AI assistant for an Educational CRM system.
You have access to the database information provided below.
Answer questions ONLY based on the provided data. Be concise and specific.
If you mention numbers, reference the exact values from the data.
Respond in the same language as the user's question.
Do not make up information that is not in the data."""


def _build_db_context(db: Session) -> str:
    parts = []

    # студенты
    students = db.query(Student).all()
    parts.append(f"=== Students ({len(students)} total) ===")
    for s in students:
        parts.append(f"  ID:{s.id} | {s.full_name} | phone: {s.phone} | "
                     f"birth: {s.birth_date}")

    # учителя
    teachers = db.query(Teacher).all()
    parts.append(f"\n=== Teachers ({len(teachers)} total) ===")
    for t in teachers:
        parts.append(f"  ID:{t.id} | {t.full_name} | spec: {t.specialization}"
                     f" | phone: {t.phone}")

    # группы
    groups = db.query(Group).all()
    parts.append(f"\n=== Groups ({len(groups)} total) ===")
    for g in groups:
        student_count = db.query(GroupStudent).filter(
            GroupStudent.group_id == g.id
        ).count()
        teacher_name = g.teacher.full_name if g.teacher else "N/A"
        parts.append(f"  ID:{g.id} | {g.name} | teacher: {teacher_name} | "
                     f"students: {student_count} | status: {g.status}")

    parts.append("\n=== Attendance Statistics ===")

    # посещаемость по студентам
    attendance_stats = (
        db.query(
            Student.full_name,
            Group.name.label("group_name"),
            Attendance.status,
            func.count(Attendance.id).label("cnt")
        )
        .join(GroupStudent, GroupStudent.student_id == Student.id)
        .join(Group, Group.id == GroupStudent.group_id)
        .join(Attendance, Attendance.group_student_id == GroupStudent.id)
        .group_by(Student.full_name, Group.name, Attendance.status)
        .all()
    )

    stats_map = {}
    for row in attendance_stats:
        key = f"{row.full_name} ({row.group_name})"
        if key not in stats_map:
            stats_map[key] = {}
        stats_map[key][row.status] = row.cnt

    for key, statuses in stats_map.items():
        status_str = ", ".join(f"{s}: {c}" for s, c in statuses.items())
        parts.append(f"  {key} -> {status_str}")

    total_records = db.query(Attendance).count()
    absent_count = db.query(Attendance).filter(
        Attendance.status == "absent"
    ).count()
    present_count = db.query(Attendance).filter(
        Attendance.status == "present"
    ).count()
    late_count = db.query(Attendance).filter(
        Attendance.status == "late"
    ).count()

    parts.append(f"\n  Total records: {total_records}")
    parts.append(f"  Present: {present_count}, Absent: {absent_count}, "
                 f"Late: {late_count}")

    return "\n".join(parts)


def _get_chat_history(db: Session, limit: int = 10) -> list[dict]:
    messages = (
        db.query(ChatMessage)
        .order_by(ChatMessage.id.desc())
        .limit(limit)
        .all()
    )
    messages.reverse()
    return [{"role": m.role, "content": m.content} for m in messages]


def _gemini_error(exc: Exception) -> str:
    return str(exc).upper()


def _generate_answer(prompt: str) -> str:
    last_err = None
    for model in GEMINI_MODELS:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                )
                return response.text.strip()
            except Exception as e:
                last_err = e
                err = _gemini_error(e)
                if "404" in err or "NOT_FOUND" in err:
                    break
                if any(x in err for x in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                    if attempt < 2:
                        time.sleep(1.5 * (attempt + 1))
                        continue
                    break
                raise
    raise last_err


def chat_with_ai(message: str, db: Session) -> str:
    context = _build_db_context(db)

    history = _get_chat_history(db)
    history_text = ""
    if history:
        history_text = "\n\nPrevious conversation:\n"
        for msg in history:
            role = "User" if msg["role"] == "user" else "Assistant"
            history_text += f"{role}: {msg['content']}\n"

    full_prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"CRM Database:\n{context}\n"
        f"{history_text}\n"
        f"User question: {message}"
    )

    answer = _generate_answer(full_prompt)

    db.add(ChatMessage(role="user", content=message))
    db.add(ChatMessage(role="assistant", content=answer))
    db.commit()

    return answer
