from pydantic import BaseModel, Field, ConfigDict, field_validator
from decimal import Decimal
from datetime import datetime


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    floor: int = Field(ge=1)
    budget: Decimal = Field(ge=0)


class DepartmentResponse(DepartmentCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class DepartmentUpdate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    floor: int = Field(ge=1)
    budget: Decimal = Field(ge=0)


class DepartmentPartialUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=255)
    floor: int | None = Field(default=None, ge=1)
    budget: Decimal | None = Field(default=None, ge=0)


class DoctorCreate(BaseModel):
    full_name: str = Field(min_length=3, max_length=100)
    specialization: str = Field(min_length=3, max_length=255)
    salary: Decimal = Field(gt=0)
    department_id: int = Field(gt=0)

    @field_validator('full_name')
    @classmethod
    def validate_full_name(cls, value):
        value = value.strip()

        if not value[0].isalpha():
            raise ValueError('Full name must start with a letter')

        return value


class DoctorResponse(DoctorCreate):
    id: int
    department: DepartmentResponse

    model_config = ConfigDict(from_attributes=True)


class DoctorUpdate(BaseModel):
    full_name: str = Field(min_length=3, max_length=100)
    specialization: str = Field(min_length=3, max_length=255)
    salary: Decimal = Field(gt=0)
    department_id: int = Field(gt=0)

    @field_validator('full_name')
    @classmethod
    def validate_full_name(cls, value):
        value = value.strip()

        if not value[0].isalpha():
            raise ValueError('Full name must start with a letter')

        return value


class DoctorPartialUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=3, max_length=100)
    specialization: str | None = Field(default=None, min_length=3, max_length=255)
    salary: Decimal | None = Field(default=None, gt=0)
    department_id: int | None = Field(default=None, gt=0)

    @field_validator('full_name')
    @classmethod
    def validate_full_name(cls, value):
        if value is None:
            return value

        value = value.strip()

        if not value or not value[0].isalpha():
            raise ValueError('Full name must start with a letter')

        return value
    

class OperationCreate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    operation_date: datetime
    cost: Decimal = Field(gt=0)
    doctor_id: int = Field(gt=0)


class OperationResponse(OperationCreate):
    id: int
    doctor: DoctorResponse

    model_config = ConfigDict(from_attributes=True)


class OperationList(BaseModel):
    total: int
    page: int
    size: int
    pages: int
    results: list[OperationResponse]


class OperationUpdate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    operation_date: datetime
    cost: Decimal = Field(gt=0)
    doctor_id: int = Field(gt=0)


class OperationPartialUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=255)
    operation_date: datetime | None = None
    cost: Decimal | None = Field(default=None, gt=0)
    doctor_id: int | None = Field(default=None, gt=0)


class DoctorShortResponse(BaseModel):
    id: int
    full_name: str
    specialization: str
    salary: Decimal
    department_id: int

    model_config = ConfigDict(from_attributes=True)


class DepartmentRead(DepartmentResponse):
    doctors: list[DoctorShortResponse] = []

    model_config = ConfigDict(from_attributes=True)


class DoctorRead(DoctorCreate):
    id: int
    department: DepartmentResponse
    operations_count: int
    total_cost: Decimal

    model_config = ConfigDict(from_attributes=True)