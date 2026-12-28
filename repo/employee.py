
from sqlalchemy.orm import Session
from models.employee import Employee
from schemas.employee import EmployeeCreate


def get_employee_by_email(db: Session, email: str):
    return (
        db.query(Employee)
        .filter(Employee.email == email)
        .first()
    ) or None


def get_by_id(db: Session, emp_id: int):
    return (
        db.query(Employee)
        .filter(Employee.id == emp_id)
        .first()
    )


def create_employee(db: Session, employee: EmployeeCreate):
    new_employee = Employee(**employee.model_dump())

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return new_employee


def get_all(db: Session):
    return db.query(Employee).all()


def update_employee(
    db: Session,
    existing_employee: Employee,
    emp: EmployeeCreate
):
    existing_employee.name = emp.name
    existing_employee.email = emp.email

    db.commit()
    db.refresh(existing_employee)

    return existing_employee


def delete_employee(db: Session, existing_employee: Employee):
    db.delete(existing_employee)
    db.commit()

    return existing_employee
