"""
Initialize the SQLite database with users and medical reports.
Run once: python init_db.py
"""

from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///my_database.db"
engine = create_engine(DATABASE_URL)
metadata = MetaData()

users_table = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("username", String(50), unique=True, nullable=False),
    Column("password", String(100), nullable=False),
)

reports_table = Table(
    "medical_reports",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("username", String(50), nullable=False),
    Column("report_date", String(20), nullable=False),
    Column("details", Text, nullable=False),
)

metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# Clear existing data so the script is idempotent
session.execute(users_table.delete())
session.execute(reports_table.delete())
session.commit()

users = [
    ("john123", "password1"),
    ("mary456", "password2"),
    ("peter789", "password3"),
    ("susan012", "password4"),
    ("bob345", "password5"),
]

for username, password in users:
    session.execute(users_table.insert().values(username=username, password=password))

reports = [
    ("john123", "2023-01-01", "Symptoms: Headache. Medication: Paracetamol. Tests: Blood test."),
    ("john123", "2023-01-02", "Symptoms: Cough. Medication: Cough Syrup. Tests: Throat swab."),
    ("mary456", "2023-02-01", "Symptoms: Fever. Medication: Ibuprofen. Tests: Blood test."),
    ("mary456", "2023-02-02", "Symptoms: Runny nose. Medication: Antihistamine. Tests: Allergy test."),
    ("peter789", "2023-03-01", "Symptoms: Stomach ache. Medication: Antacid. Tests: Ultrasound."),
    ("peter789", "2023-03-02", "Symptoms: Nausea. Medication: Pepto-Bismol. Tests: Blood test."),
    ("susan012", "2023-04-01", "Symptoms: Joint pain. Medication: Ibuprofen. Tests: X-ray."),
    ("susan012", "2023-04-02", "Symptoms: Back pain. Medication: Paracetamol. Tests: MRI."),
    ("bob345", "2023-05-01", "Symptoms: Chest pain. Medication: Aspirin. Tests: EKG."),
    ("bob345", "2023-05-02", "Symptoms: Shortness of breath. Medication: Albuterol. Tests: Spirometry."),
]

for username, report_date, details in reports:
    session.execute(
        reports_table.insert().values(
            username=username, report_date=report_date, details=details
        )
    )

session.commit()
session.close()
print("Database initialized successfully: my_database.db")
print("Users:", [u[0] for u in users])
