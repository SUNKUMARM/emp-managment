from database import SessionLocal
from models.employee import Employee
from models.department import Department

db = SessionLocal()

try:
    employee = db.query(Employee).filter(
        Employee.name == "akash"
    ).first()

    print("Employee:", employee.name)
    print("Department:", employee.department.department_name)

    department = db.query(Department).filter(
        Department.department_name == "IT"
    ).first()

    print("Department:", department.department_name)

    for emp in department.employees:
        print("Employee:", emp.name)

finally:
    db.close()