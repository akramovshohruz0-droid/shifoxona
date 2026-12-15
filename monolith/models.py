from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Department(db.Model):
    __tablename__ = "departments"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.String(255))
    doctors = db.relationship("Doctor", backref="department")

    @property
    def label(self):
        return self.name


class Doctor(db.Model):
    __tablename__ = "doctors"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    specialty = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    appointments = db.relationship(
        "Appointment", backref="doctor", cascade="all, delete-orphan"
    )

    @property
    def label(self):
        return f"{self.full_name} ({self.specialty})"


class Patient(db.Model):
    __tablename__ = "patients"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    address = db.Column(db.String(255))
    appointments = db.relationship(
        "Appointment", backref="patient", cascade="all, delete-orphan"
    )

    @property
    def label(self):
        return self.full_name


class Appointment(db.Model):
    __tablename__ = "appointments"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False)
    appointment_time = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.String(255))
    status = db.Column(db.String(30), nullable=False, default="kutilmoqda")
