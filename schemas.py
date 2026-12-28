from pydantic import BaseModel, Field, ConfigDict

class EmployeeCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    email: str = Field(min_length=3, max_length=100)


class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: str

    model_config = ConfigDict(from_attributes=True)