
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas.employee import EmployeeCreate, EmployeeResponse
from security import get_current_admin, get_current_user
from service.employee import (
    create_emp,
    get_all_emps,
    get_emp_by_id,
    update_emp,
    delete_emp
)


router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


@router.post(
    "/create",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED
)
def create_emp_route(
    emp: EmployeeCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    return create_emp(db, emp, background_tasks)


@router.get("/", response_model=List[EmployeeResponse])
def get_all_emps_route(
    db: Session = Depends(get_db), 
    current_user:User = Depends(get_current_user)
):
    return get_all_emps(db)


@router.get("/{emp_id}", response_model=EmployeeResponse)
def get_emp_by_id_route(
    emp_id: int,
    db: Session = Depends(get_db)
):
    return get_emp_by_id(db, emp_id)


@router.put("/{emp_id}", response_model=EmployeeResponse)
def update_emp_route(
    emp_id: int,
    emp: EmployeeCreate,
    db: Session = Depends(get_db)
):
    return update_emp(db, emp_id, emp)


@router.delete("/{emp_id}")
def delete_emp_route(
    emp_id: int,
    db: Session = Depends(get_db)
):
    return delete_emp(db, emp_id)
