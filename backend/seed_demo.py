import json
import sys
from datetime import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.database.database import SessionLocal, create_tables
from app.database.models import Doctor, DoctorWeeklyAvailability


DEFAULT_WINDOWS = (
    (time(9, 0), time(12, 0)),
    (time(14, 0), time(17, 0)),
)


def main() -> int:
    create_tables()
    doctors_file = Path(__file__).resolve().parents[1] / "data" / "doctors.json"
    doctors_data = json.loads(doctors_file.read_text(encoding="utf-8"))

    with SessionLocal() as db:
        if db.query(Doctor).count() == 0:
            for index, item in enumerate(doctors_data, start=1):
                doctor = Doctor(
                    id=index,
                    name=item["name"],
                    email=f"demo.doctor{index}@healthsample.example",
                    specialization=item["specialization"],
                    hospital=item["hospital"],
                    experience=item.get("experience"),
                    consultation_fee=500 + (index * 50),
                    appointment_duration_minutes=30,
                )
                db.add(doctor)
                db.flush()

                for weekday in range(0, 6):
                    for start_time, end_time in DEFAULT_WINDOWS:
                        db.add(
                            DoctorWeeklyAvailability(
                                doctor_id=doctor.id,
                                weekday=weekday,
                                start_time=start_time,
                                end_time=end_time,
                            )
                        )

            db.commit()
            print(f"Seeded {len(doctors_data)} demo doctors and weekly schedules")
        else:
            print("Doctors already exist; no doctor data changed")

        if db.query(DoctorWeeklyAvailability).count() == 0:
            doctors = db.query(Doctor).all()
            for doctor in doctors:
                for weekday in range(0, 6):
                    for start_time, end_time in DEFAULT_WINDOWS:
                        db.add(
                            DoctorWeeklyAvailability(
                                doctor_id=doctor.id,
                                weekday=weekday,
                                start_time=start_time,
                                end_time=end_time,
                            )
                        )
            db.commit()
            print("Created missing weekly schedules")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
