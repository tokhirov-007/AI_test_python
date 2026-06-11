import random
from datetime import date, timedelta, datetime

from app.database import engine, SessionLocal, Base
from app.models import Student, Teacher, Group, GroupStudent, Attendance


FIRST_NAMES = [
    "Ali", "Jasur", "Nodira", "Sardor", "Malika",
    "Bekzod", "Dilnoza", "Otabek", "Kamola", "Sherzod",
    "Aziza", "Bobur", "Nilufar", "Islom", "Gulnora",
    "Akbar", "Madina", "Davron", "Zulfiya", "Farrux",
]

LAST_NAMES = [
    "Valiyev", "Karimov", "Tursunov", "Abdullayev", "Rahimova",
    "Ergashev", "Yusupova", "Jumayev", "Mirzayeva", "Nazarov",
    "Xasanova", "Sultanov", "Ismoilova", "Raxmatullayev", "Saidova",
    "Umarov", "Qodirova", "Nurmatov", "Aliyeva", "Mahmudov",
]

TEACHER_NAMES = [
    ("Rustam Xolmatov", "Mathematics"),
    ("Dilorom Ashurova", "English"),
    ("Anvar Toshpulatov", "Physics"),
    ("Sevara Mirkomilova", "Computer Science"),
    ("Baxtiyor Ruziyev", "Chemistry"),
]

GROUP_NAMES = [
    "Math-101", "Math-201", "Eng-101", "Eng-202",
    "Phys-101", "CS-101", "CS-301", "Chem-101",
    "Chem-201", "Eng-301",
]

ATTENDANCE_STATUSES = ["present", "absent", "late"]
ATTENDANCE_WEIGHTS = [0.65, 0.20, 0.15]  # вероятности


def generate_phone():
    return f"+99890{random.randint(1000000, 9999999)}"


def generate_birth_date():
    start = date(2000, 1, 1)
    end = date(2007, 12, 31)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # очищаем таблицы перед заполнением
        db.query(Attendance).delete()
        db.query(GroupStudent).delete()
        db.query(Group).delete()
        db.query(Student).delete()
        db.query(Teacher).delete()
        db.commit()

        # --- Учителя ---
        teachers = []
        for name, spec in TEACHER_NAMES:
            t = Teacher(
                full_name=name,
                specialization=spec,
                phone=generate_phone()
            )
            db.add(t)
            teachers.append(t)
        db.commit()

        # --- Студенты ---
        students = []
        used_names = set()
        for i in range(20):
            # генерируем уникальные комбинации имён
            while True:
                full_name = f"{FIRST_NAMES[i]} {LAST_NAMES[i]}"
                if full_name not in used_names:
                    used_names.add(full_name)
                    break
            s = Student(
                full_name=full_name,
                phone=generate_phone(),
                birth_date=generate_birth_date()
            )
            db.add(s)
            students.append(s)
        db.commit()

        # --- Группы ---
        groups = []
        for i, name in enumerate(GROUP_NAMES):
            teacher = teachers[i % len(teachers)]
            g = Group(
                name=name,
                teacher_id=teacher.id,
                start_date=date(2025, 9, 1) + timedelta(days=i * 7),
                status="active" if i < 8 else "completed"
            )
            db.add(g)
            groups.append(g)
        db.commit()

        # --- Распределяем студентов по группам ---
        group_students = []
        for student in students:
            # каждый студент попадает в 1-3 группы
            num_groups = random.randint(1, 3)
            selected_groups = random.sample(groups, min(num_groups, len(groups)))
            for group in selected_groups:
                gs = GroupStudent(
                    group_id=group.id,
                    student_id=student.id,
                    status="active"
                )
                db.add(gs)
                group_students.append(gs)
        db.commit()

        # --- Посещаемость ---
        records_created = 0
        base_date = date(2025, 9, 15)

        while records_created < 100:
            gs = random.choice(group_students)
            att_date = base_date + timedelta(days=random.randint(0, 90))
            status = random.choices(
                ATTENDANCE_STATUSES,
                weights=ATTENDANCE_WEIGHTS
            )[0]

            record = Attendance(
                group_student_id=gs.id,
                date=att_date,
                status=status
            )
            db.add(record)
            records_created += 1

        db.commit()

        # итоговая статистика
        print(f"Seed data created:")
        print(f"  Teachers:   {len(teachers)}")
        print(f"  Students:   {len(students)}")
        print(f"  Groups:     {len(groups)}")
        print(f"  Enrollments: {len(group_students)}")
        print(f"  Attendance: {records_created}")
        print("Done!")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
