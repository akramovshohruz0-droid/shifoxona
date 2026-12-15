from datetime import date, datetime, timedelta

from models import Appointment, Department, Doctor, Patient, db


def seed_demo():
    if Department.query.first():
        return
    d1, d2, d3 = (Department(name=n, description=t) for n, t in [
        ("Terapiya", "Umumiy ko'rik"), ("Kardiologiya", "Yurak kasalliklari"),
        ("Pediatriya", "Bolalar bo'limi")])
    db.session.add_all([d1, d2, d3])
    db.session.flush()
    docs = [Doctor(full_name="Karimov Aziz", specialty="Terapevt", phone="+998901112233", department_id=d1.id),
            Doctor(full_name="Rahimova Dilfuza", specialty="Kardiolog", phone="+998902223344", department_id=d2.id),
            Doctor(full_name="Yusupov Bobur", specialty="Pediatr", phone="+998903334455", department_id=d3.id)]
    pats = [Patient(full_name="Aliyev Jasur", birth_date=date(1990, 5, 14), phone="+998931234567", address="Toshkent"),
            Patient(full_name="Nazarova Malika", birth_date=date(1985, 11, 2), phone="+998945551122", address="Samarqand"),
            Patient(full_name="Tursunov Sardor", birth_date=date(2015, 3, 21), phone="+998977778899", address="Buxoro"),
            Patient(full_name="Ergasheva Nilufar", birth_date=date(1978, 8, 30), phone="+998909990011", address="Toshkent")]
    db.session.add_all(docs + pats)
    db.session.flush()
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    plan = [(0, 0, 1, "Umumiy ko'rik", "tasdiqlangan"), (1, 1, 5, "Yurak og'rig'i", "kutilmoqda"),
            (2, 2, 20, "Emlash", "kutilmoqda"), (3, 0, 30, "Nazorat", "kutilmoqda"),
            (0, 1, 70, "EKG", "kutilmoqda")]
    for p, d, h, reason, st in plan:
        db.session.add(Appointment(patient_id=pats[p].id, doctor_id=docs[d].id,
                                   appointment_time=now + timedelta(hours=h),
                                   reason=reason, status=st))
    db.session.commit()
