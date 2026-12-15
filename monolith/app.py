import os
import re
from datetime import datetime, timedelta

from flask import (Flask, abort, flash, jsonify, redirect, render_template,
                   request, url_for)
from sqlalchemy import or_

from models import Appointment, Department, Doctor, Patient, db
from reminder_client import get_reminders

STATUSES = ["kutilmoqda", "tasdiqlangan", "bekor qilingan", "yakunlangan"]
PHONE_RE = re.compile(r"^\+?[0-9 \-()]{7,20}$")


def F(key, label, kind="text", required=True, **kw):
    return dict(key=key, label=label, kind=kind, required=required, **kw)


def _like(q):
    return f"%{q}%"


def _validate_appointment(data, obj):
    errors = []
    if data.get("doctor_id") and data.get("appointment_time"):
        q = Appointment.query.filter(
            Appointment.doctor_id == data["doctor_id"],
            Appointment.appointment_time == data["appointment_time"],
            Appointment.status != "bekor qilingan",
        )
        if obj is not None and obj.id:
            q = q.filter(Appointment.id != obj.id)
        if q.first():
            errors.append("Bu shifokorning ko'rsatilgan vaqtda boshqa qabuli bor.")
    return errors


def _validate_department(data, obj):
    q = Department.query.filter(Department.name == data.get("name"))
    if obj is not None and obj.id:
        q = q.filter(Department.id != obj.id)
    return ["Bunday nomli bo'lim mavjud."] if q.first() else []


RESOURCES = {
    "departments": dict(
        model=Department, title="Bo'limlar", singular="Bo'lim",
        fields=[F("name", "Nomi"), F("description", "Tavsif", required=False)],
        cols=[("ID", lambda o: o.id), ("Nomi", lambda o: o.name),
              ("Tavsif", lambda o: o.description or ""),
              ("Shifokorlar", lambda o: len(o.doctors))],
        search=lambda q: or_(Department.name.ilike(_like(q)),
                             Department.description.ilike(_like(q))),
        validate=_validate_department,
    ),
    "doctors": dict(
        model=Doctor, title="Shifokorlar", singular="Shifokor",
        fields=[F("full_name", "F.I.Sh."), F("specialty", "Mutaxassisligi"),
                F("phone", "Telefon", "tel", required=False),
                F("department_id", "Bo'lim", "fk", model=Department)],
        cols=[("ID", lambda o: o.id), ("F.I.Sh.", lambda o: o.full_name),
              ("Mutaxassisligi", lambda o: o.specialty),
              ("Telefon", lambda o: o.phone or ""),
              ("Bo'lim", lambda o: o.department.name)],
        search=lambda q: or_(Doctor.full_name.ilike(_like(q)),
                             Doctor.specialty.ilike(_like(q))),
    ),
    "patients": dict(
        model=Patient, title="Bemorlar", singular="Bemor",
        fields=[F("full_name", "F.I.Sh."), F("birth_date", "Tug'ilgan sana", "date"),
                F("phone", "Telefon", "tel"), F("address", "Manzil", required=False)],
        cols=[("ID", lambda o: o.id), ("F.I.Sh.", lambda o: o.full_name),
              ("Tug'ilgan sana", lambda o: o.birth_date.strftime("%d.%m.%Y")),
              ("Telefon", lambda o: o.phone), ("Manzil", lambda o: o.address or "")],
        search=lambda q: or_(Patient.full_name.ilike(_like(q)),
                             Patient.phone.ilike(_like(q))),
    ),
    "appointments": dict(
        model=Appointment, title="Qabullar", singular="Qabul",
        fields=[F("patient_id", "Bemor", "fk", model=Patient),
                F("doctor_id", "Shifokor", "fk", model=Doctor),
                F("appointment_time", "Qabul vaqti", "datetime"),
                F("reason", "Murojaat sababi", required=False),
                F("status", "Holati", "choice", options=STATUSES)],
        cols=[("ID", lambda o: o.id), ("Bemor", lambda o: o.patient.full_name),
              ("Shifokor", lambda o: o.doctor.full_name),
              ("Vaqti", lambda o: o.appointment_time.strftime("%d.%m.%Y %H:%M")),
              ("Sabab", lambda o: o.reason or ""), ("Holati", lambda o: o.status)],
        search=lambda q: or_(
            Appointment.patient.has(Patient.full_name.ilike(_like(q))),
            Appointment.doctor.has(Doctor.full_name.ilike(_like(q))),
            Appointment.reason.ilike(_like(q))),
        validate=_validate_appointment,
        order=Appointment.appointment_time.desc(),
    ),
}


def parse_form(res, form, obj=None):
    data, errors = {}, []
    for f in res["fields"]:
        raw = (form.get(f["key"]) or "").strip()
        if not raw:
            if f["required"]:
                errors.append(f"«{f['label']}» maydoni to'ldirilishi shart.")
            data[f["key"]] = None
            continue
        try:
            kind = f["kind"]
            if kind == "date":
                data[f["key"]] = datetime.strptime(raw, "%Y-%m-%d").date()
            elif kind == "datetime":
                data[f["key"]] = datetime.strptime(raw, "%Y-%m-%dT%H:%M")
            elif kind == "fk":
                val = int(raw)
                if db.session.get(f["model"], val) is None:
                    raise ValueError
                data[f["key"]] = val
            elif kind == "choice":
                if raw not in f["options"]:
                    raise ValueError
                data[f["key"]] = raw
            elif kind == "tel":
                if not PHONE_RE.match(raw):
                    raise ValueError
                data[f["key"]] = raw
            else:
                data[f["key"]] = raw[:255]
        except ValueError:
            errors.append(f"«{f['label']}» maydonida noto'g'ri qiymat.")
    if not errors and res.get("validate"):
        errors += res["validate"](data, obj)
    return data, errors


def obj_to_form(res, obj):
    out = {}
    for f in res["fields"]:
        v = getattr(obj, f["key"])
        if v is None:
            out[f["key"]] = ""
        elif f["kind"] == "date":
            out[f["key"]] = v.strftime("%Y-%m-%d")
        elif f["kind"] == "datetime":
            out[f["key"]] = v.strftime("%Y-%m-%dT%H:%M")
        else:
            out[f["key"]] = str(v)
    return out


def fk_options(res):
    return {f["key"]: [(o.id, o.label) for o in f["model"].query.order_by(f["model"].id)]
            for f in res["fields"] if f["kind"] == "fk"}


def create_app(config=None):
    app = Flask(__name__)
    db_url = os.getenv("DATABASE_URL", "sqlite:///hospital.db")
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-change-me"),
        SQLALCHEMY_DATABASE_URI=db_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    if config:
        app.config.update(config)
    db.init_app(app)

    with app.app_context():
        try:
            db.create_all()
        except Exception:  # bir nechta worker bir vaqtda yaratganda
            db.session.rollback()
        if os.getenv("SEED_DEMO", "false").lower() == "true":
            from seed import seed_demo
            seed_demo()

    def get_res(name):
        if name not in RESOURCES:
            abort(404)
        return RESOURCES[name]

    @app.route("/")
    def index():
        stats = {k: v["model"].query.count() for k, v in RESOURCES.items()}
        upcoming = (Appointment.query
                    .filter(Appointment.appointment_time >= datetime.now())
                    .order_by(Appointment.appointment_time).limit(5).all())
        return render_template("index.html", stats=stats, upcoming=upcoming,
                               resources=RESOURCES)

    @app.route("/<res_name>/")
    def list_view(res_name):
        res = get_res(res_name)
        q = request.args.get("q", "").strip()
        query = res["model"].query
        if q:
            query = query.filter(res["search"](q))
        query = query.order_by(res.get("order", res["model"].id))
        return render_template("list.html", res=res, res_name=res_name,
                               rows=query.all(), q=q)

    def _form(res_name, obj=None):
        res = get_res(res_name)
        if request.method == "POST":
            data, errors = parse_form(res, request.form, obj)
            if errors:
                for e in errors:
                    flash(e, "error")
                values = request.form
            else:
                obj = obj or res["model"]()
                for k, v in data.items():
                    setattr(obj, k, v)
                db.session.add(obj)
                db.session.commit()
                flash("Saqlandi.", "ok")
                return redirect(url_for("list_view", res_name=res_name))
        else:
            values = obj_to_form(res, obj) if obj else {}
        return render_template("form.html", res=res, res_name=res_name,
                               values=values, options=fk_options(res),
                               editing=obj is not None)

    @app.route("/<res_name>/new", methods=["GET", "POST"])
    def create_view(res_name):
        return _form(res_name)

    @app.route("/<res_name>/<int:obj_id>/edit", methods=["GET", "POST"])
    def edit_view(res_name, obj_id):
        res = get_res(res_name)
        obj = db.get_or_404(res["model"], obj_id)
        return _form(res_name, obj)

    @app.route("/<res_name>/<int:obj_id>/delete", methods=["POST"])
    def delete_view(res_name, obj_id):
        res = get_res(res_name)
        obj = db.get_or_404(res["model"], obj_id)
        if isinstance(obj, Department) and obj.doctors:
            flash("Bo'limda shifokorlar bor, avval ularni o'chiring yoki ko'chiring.", "error")
        else:
            db.session.delete(obj)
            db.session.commit()
            flash("O'chirildi.", "ok")
        return redirect(url_for("list_view", res_name=res_name))

    # ---- Qabul eslatmalari (modernizatsiya qilinadigan modul) ----
    def _reminder_items(hours):
        now = datetime.now()
        appts = (Appointment.query
                 .filter(Appointment.appointment_time >= now,
                         Appointment.appointment_time <= now + timedelta(hours=hours),
                         Appointment.status.in_(["kutilmoqda", "tasdiqlangan"]))
                 .order_by(Appointment.appointment_time).all())
        items = [{"id": a.id, "patient_name": a.patient.full_name,
                  "doctor_name": a.doctor.full_name, "specialty": a.doctor.specialty,
                  "appointment_time": a.appointment_time.isoformat(timespec="minutes")}
                 for a in appts]
        return appts, items

    @app.route("/reminders")
    def reminders_view():
        hours = request.args.get("hours", 48, type=int)
        appts, items = _reminder_items(hours)
        reminders, mode, ms = get_reminders(items) if items else ([], "—", 0)
        by_id = {r["appointment_id"]: r for r in reminders}
        return render_template("reminders.html", appts=appts, by_id=by_id,
                               mode=mode, ms=ms, hours=hours)

    # ---- JSON API ----
    @app.route("/api/reminders")
    def api_reminders():
        hours = request.args.get("hours", 48, type=int)
        _, items = _reminder_items(hours)
        reminders, mode, ms = get_reminders(items) if items else ([], "—", 0)
        return jsonify(mode=mode, elapsed_ms=ms, reminders=reminders)

    @app.route("/api/stats")
    def api_stats():
        return jsonify({k: v["model"].query.count() for k, v in RESOURCES.items()})

    @app.route("/health")
    def health():
        return jsonify(status="ok", service="monolith")

    return app
