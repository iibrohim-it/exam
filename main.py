from contextlib import asynccontextmanager
from typing import Annotated
from database import Session, get_db
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload, selectinload, Query
from models import Department, Doctor, Operation
from schemas import (DepartmentCreate, DepartmentResponce, DepartmentUpdate, DepartmentPartialUpdate,
                     DepartmentRead, DoctorRead, DoctorCreate, 
                     DoctorResponce, DoctorUpdate, DoctorPartialUpdate,
                     OperationCreate, OperationResponce, OperationUpdate, OperationPartialUpdate
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title='BookStore with SQLAlchemy', lifespan=lifespan)
DB = Annotated[Session, Depends(get_db)]


@app.post('/departments', response_model=DepartmentResponce, status_code=201)
def create_department(data: DepartmentCreate, db: DB):
    department = Department(**data.model_dump())
    db.add(department)
    db.commit()
    db.refresh(department)

    return department


@app.get('/departments', response_model=list[DepartmentRead])
def list_department(db: DB):
    stmt = select(Department).options(selectinload(Department.doctors)).order_by(Department.id)
    return db.scalars(stmt).all()


@app.get('/departments/{department_id}', response_model=DepartmentRead)
def get_department(department_id: int, db:DB):
    stmt = select(Department).options(selectinload(Department.doctors)).where(Department.id == department_id)
    department = db.scalar(stmt)
    if department is None:
        raise HTTPException(404, 'Department not found!')
    return {
        'id': department.id,
        'name': department.name,
        'floor': department.floor,
        'budget': department.budget,
        'doctors': department.doctors
    }


@app.put('/departments/{department_id}', response_model=DepartmentResponce)
def put_department(department_id: int, data: DepartmentUpdate, db: DB):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(404, 'Department not found!')

    for key, value in data.model_dump().items():
        setattr(department, key, value)

    db.commit()
    db.refresh(department)

    return department


@app.patch('/departments/{department_id}', response_model=DepartmentResponce)
def patch_department(department_id: int, data: DepartmentPartialUpdate, db: DB):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(404, 'Department not found!')

    changes = data.model_dump(exclude_unset=True)

    if any(value is None for value in changes.items()):
        raise HTTPException(422, 'Field cannot be null!')

    for key, value in changes.items():
        setattr(department, key, value)

    db.commit()
    db.refresh(department)

    return department 


@app.delete('/departments/{department_id}', status_code=204)
def delete_department(department_id: int, db: DB):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(404, 'Department not found!')

    db.delete(department)
    db.commit()

    return None


@app.post('/doctors', response_model=DoctorResponce, status_code=201)
def create_doctor(data: DoctorCreate, db: DB):
    department = db.get(Department, data.department_id)
    if department is None:
        raise HTTPException(404, 'Department not found!')
    doctor = Doctor(**data.model_dump())
    db.add(doctor)
    db.commit()
    db.refresh(doctor)

    return doctor


@app.get('/doctors', response_model=list[DoctorRead])
def list_doctor(db: DB):
    stmt = select(Doctor).options(joinedload(Doctor.department
    ).selectinload(Doctor.operations)).order_by(Doctor.id)
    return db.scalars(stmt).all()


@app.get('/doctors/{doctor_id}', response_model=DoctorResponce)
def get_doctor(doctor_id: int, db: DB):
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        raise HTTPException(404, 'Doctor not found!')
    return doctor


@app.put('/doctors/{doctor_id}', response_model=DoctorResponce)
def put_doctor(doctor_id: int, data: DoctorUpdate, db: DB):
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        return HTTPException(404, 'Doctor not found!')

    for key, value in data.model_dump().items():
        setattr(doctor, key, value)

    db.commit()
    db.refresh(doctor)

    return doctor


@app.patch('/doctors/{doctor_id}', response_model=DoctorResponce)
def patch_doctor(doctor_id: int, data: DoctorPartialUpdate, db: DB):
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        raise HTTPException(404, 'Doctor not found!')

    changes = data.model_dump(exclude_unset=True)

    if any(value is None for value in changes.items()):
        raise HTTPException(422, 'Field cannot be null!')

    for key, value in changes.items():
        setattr(doctor, key, value)

    db.commit()
    db.refresh(doctor)

    return doctor 


@app.delete('/doctors/{doctor_id}', status_code=204)
def delete_doctor(doctor_id: int, db: DB):
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        raise HTTPException(404, 'Doctor not found!')

    db.delete(doctor)
    db.commit()

    return None


@app.post('/operations', response_model=OperationResponce, status_code=201)
def create_operation(data: OperationCreate, db: DB):
    doctor = db.get(Doctor, data.doctor_id)
    if doctor is None:
        raise HTTPException(404, 'Doctor not found!')
    operation = Operation(**data.model_dump())
    db.add(operation)
    db.commit()
    db.refresh(operation)

    return operation


@app.get('/operations', response_model=list[OperationResponce])
def list_operation(
    db: DB, 
    page: int | None = Query(None, ge=1),
    size: int | None = Query(None, ge=1, le=100),
    sort_by: str | None = None,
    order: str = 'asc'
    ):
    stmt = select(Operation).options(selectinload(Operation.doctors))

    if sort_by is not None:
        if sort_by not in ['id', 'name', 'cost', 'operation_date']:
            raise HTTPException(400, 'Invalid sort field!')

        sort_column = getattr(Operation, sort_by)

        if order == 'desc':
            sort_column = sort_column.desc()
        elif order == 'asc':
            sort_column = sort_column.asc()
        else:
            raise HTTPException(400, 'Invalid sort order!')

        stmt = stmt.order_by(sort_column)

    if page is not None or size is not None:
        page = page or 1
        size = page or 10
        stmt = stmt.limit(size).offset((page -1) * size)
    return db.scalars(stmt).all()


@app.get('/operations/{operation_id}', response_model=OperationResponce)
def get_operation(operation_id:int, db: DB):
    operation = db.get(Operation, operation_id)
    if operation is None:
        raise HTTPException(404, 'Operation not found!')
    return operation


@app.put('/operations/{operation_id}', response_model=OperationResponce)
def put_operation(operation_id: int, data: OperationUpdate, db: DB):
    operation = db.get(Operation, operation_id)
    if operation is None:
        return HTTPException(404, 'Operation not found!')

    for key, value in data.model_dump().items():
        setattr(operation, key, value)

    db.commit()
    db.refresh(operation)

    return operation


@app.patch('/operation/{operation_id}', response_model=OperationResponce)
def patch_operation(operation_id: int, data: OperationPartialUpdate, db: DB):
    operation = db.get(Operation, operation_id)
    if operation is None:
        raise HTTPException(404, 'Operation not found!')

    changes = data.model_dump(exclude_unset=True)

    if any(value is None for value in changes.items()):
        raise HTTPException(422, 'Field cannot be null!')

    for key, value in changes.items():
        setattr(operation, key, value)

    db.commit()
    db.refresh(operation)

    return operation 


@app.delete('/operation/{operation_id}', status_code=204)
def delete_operation(operation_id: int, db: DB):
    operation = db.get(Operation, operation_id)
    if operation is None:
        raise HTTPException(404, 'Operation not found!')

    db.delete(operation)
    db.commit()

    return None