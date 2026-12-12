from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    floor: int = Field(gt=0)
    budget: Decimal = Field(gt=0)


class DepartmentResponce(DepartmentCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class DepartmentUpdate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    floor: int = Field(gt=0)
    budget: Decimal = Field(gt=0)


class DepartmentPartialUpdate(BaseModel):
    name: str = None | Field(default=None, min_length=3, max_length=255)
    floor: int = None| Field(default=None, gt=0)
    budget: Decimal = None | Field(default=None, gt=0)


class DoctorCreate(BaseModel):
    full_name: str = Field(min_length=3, max_length=255)
    specialization: str = Field(min_length=3, max_length=255)
    salary: Decimal = Field(gt=0)
    department_id: int = Field(gt=0)


class DoctorResponce(DoctorCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class DoctorUpdate(BaseModel):
    full_name: str = Field(min_length=3, max_length=255)
    specialization: str = Field(min_length=3, max_length=255)
    salary: Decimal = Field(gt=0)


class DoctorPartialUpdate(BaseModel):
    full_name: str = None | Field(min_length=3, max_length=255)
    specialization: str = None | Field(min_length=3, max_length=255)
    salary: Decimal = None | Field(gt=0)


class OperationCreate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    operation_date: datetime
    cost: Decimal = Field(gt=0)
    doctor_id: int = Field(gt=0)


class OperationResponce(OperationCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class OperationUpdate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    operation_date: datetime
    cost: Decimal = Field(gt=0)


class OperationPartialUpdate(BaseModel):
    name: str = None | Field(min_length=3, max_length=255)
    operation_date: None | datetime
    cost: Decimal = None | Field(gt=0)


class DepartmentRead(DepartmentCreate):
    id: int
    doctors: list[DoctorResponce]

    model_config = ConfigDict(from_attributes=True)


class DoctorRead(DoctorCreate):
    id: int
    department: DepartmentResponce
    operations: list[OperationResponce]

    model_config = ConfigDict(from_attributes=True)
