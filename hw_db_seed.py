"""Seed two related tables so that answering a question requires a JOIN.

    departments(id PK, name, location)
    employees(id PK, full_name, department_id -> departments.id, salary, country)

Run once before starting the server:  python hw_db_seed.py
"""
from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    insert,
)

from hw_db import get_engine

metadata = MetaData()

departments = Table(
    "departments",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(50), nullable=False),
    Column("location", String(50), nullable=False),
)

employees = Table(
    "employees",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("full_name", String(100), nullable=False),
    Column("department_id", Integer, ForeignKey("departments.id"), nullable=False),
    Column("salary", Integer, nullable=False),
    Column("country", String(50), nullable=False),
)

DEPARTMENTS = [
    {"id": 1, "name": "Engineering", "location": "Berlin"},
    {"id": 2, "name": "Sales", "location": "London"},
    {"id": 3, "name": "HR", "location": "Istanbul"},
]

EMPLOYEES = [
    {"full_name": "Alice Johnson", "department_id": 1, "salary": 145000, "country": "USA"},
    {"full_name": "Bob Smith", "department_id": 1, "salary": 132000, "country": "USA"},
    {"full_name": "Defne Yılmaz", "department_id": 1, "salary": 120000, "country": "Türkiye"},
    {"full_name": "Carlos Ruiz", "department_id": 2, "salary": 98000, "country": "Spain"},
    {"full_name": "Diana Wilson", "department_id": 2, "salary": 156000, "country": "USA"},
    {"full_name": "Emir Demir", "department_id": 2, "salary": 88000, "country": "Türkiye"},
    {"full_name": "Fatima Khan", "department_id": 3, "salary": 76000, "country": "UK"},
    {"full_name": "George Brown", "department_id": 3, "salary": 81000, "country": "USA"},
]


def main():
    engine = get_engine()
    metadata.drop_all(engine)
    metadata.create_all(engine)
    with engine.begin() as conn:
        conn.execute(insert(departments), DEPARTMENTS)
        conn.execute(insert(employees), EMPLOYEES)
    print(f"Seeded {len(DEPARTMENTS)} departments and {len(EMPLOYEES)} employees into {engine.url}")


if __name__ == "__main__":
    main()