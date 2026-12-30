
from fastapi import BackgroundTasks, HTTPException
from sqlalchemy.orm import Session

from schemas.employee import EmployeeCreate
from repo.employee import (
    get_employee_by_email,
    create_employee,
    get_all,
    get_by_id,
    update_employee,
    delete_employee
)
from tasks import send_welcome_email


def create_emp(db: Session, employee: EmployeeCreate, background_tasks: BackgroundTasks):
    existing_employee = get_employee_by_email(db, employee.email)

    if existing_employee:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    created_emp = create_employee(db, employee)
    background_tasks.add_task(
            send_welcome_email,
            created_emp.email
        )

    return created_emp
        


def get_all_emps(db: Session):
    return get_all(db)


def get_emp_by_id(db: Session, emp_id: int):
    employee = get_by_id(db, emp_id)

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


def update_emp(db: Session, emp_id: int, emp: EmployeeCreate):
    existing_employee = get_emp_by_id(db, emp_id)

    # Check whether another employee already uses this email
    email_employee = get_employee_by_email(db, emp.email)

    if email_employee and email_employee.id != emp_id:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return update_employee(db, existing_employee, emp)


def delete_emp(db: Session, emp_id: int):
    existing_employee = get_emp_by_id(db, emp_id)

    return delete_employee(db, existing_employee)
