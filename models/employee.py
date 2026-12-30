from sqlalchemy import Column, ForeignKey, Integer, String
from database import Base
from models import department

class Employee(Base):
        __tablename__ = "employees"

        id = Column(Integer, primary_key=True, index=True)
        name = Column(String(10), nullable=False)
        email = Column(String(50), nullable=False, unique=True)
        department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
