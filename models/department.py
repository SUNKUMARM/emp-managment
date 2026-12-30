from sqlalchemy import Column, Integer, String
from database import Base

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    department_name = Column(String(50), nullable=False, unique=True)