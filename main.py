from contextlib import asynccontextmanager
from typing import Annotated
from database import Session, get_db
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload, selectinload
from models import Department, Doctor, Operation
from schemas import (DepartmentCreate, DepartmentResponse, DepartmentUpdate, DepartmentPartialUpdate,
                    DepartmentRead, DoctorCreate, DoctorResponse, DoctorRead, DoctorUpdate, 
                    DoctorPartialUpdate, OperationCreate, OperationResponse, 
                    OperationList, OperationUpdate, OperationPartialUpdate
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title='BookStore with SQLAlchemy', lifespan=lifespan)
DB = Annotated[Session, Depends(get_db)]


@app.post('/departments', response_model=DepartmentResponse, status_code=201)
def create_department(data: DepartmentCreate, db: DB):
    department = db.scalar(select(Department).where(Department.name == data.name))
    if department:
        raise HTTPException(400, 'Department name already exists!')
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
    stmt = select(Department).options(selectinload
        (Department.doctors)).where(Department.id == department_id)
    
    department = db.scalar(stmt)
    if department is None:
        raise HTTPException(404, 'Department not found!')
    
    return department


@app.put('/departments/{department_id}', response_model=DepartmentResponse)
def put_department(department_id: int, data: DepartmentUpdate, db: DB):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(404, 'Department not found!')

    existing = db.scalar(select(Department).where
    (Department.name == data.name, Department.id != department_id))

    if existing:
        raise HTTPException(400, 'Department name already exists')

    for key, value in data.model_dump().items():
        setattr(department, key, value)

    db.commit()
    db.refresh(department)

    return department


@app.patch('/departments/{department_id}', response_model=DepartmentResponse)
def patch_department(department_id: int, data: DepartmentPartialUpdate, db: DB):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(404, 'Department not found!')

    changes = data.model_dump(exclude_unset=True)

    if any(value is None for value in changes.values()):
        raise HTTPException(422, 'Field cannot be null!')

    if 'name' in changes:
        existing = db.scalar(select(Department).where
        (Department.name == changes['name'], Department.id != department_id))

        if existing:
            raise HTTPException(400, 'Department name already exists')
        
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


@app.post('/doctors', response_model=DoctorResponse, status_code=201)
def create_doctor(data: DoctorCreate, db: DB):
    department = db.get(Department, data.department_id)
    if department is None:
        raise HTTPException(404, 'Department not found!')
    doctor = Doctor(**data.model_dump())
    db.add(doctor)
    db.commit()
    db.refresh(doctor)

    return doctor


@app.get('/doctors', response_model=list[DoctorResponse])
def list_doctor(db: DB):
    stmt = select(Doctor).options(joinedload(Doctor.department)
    ).order_by(Doctor.id)
    return db.scalars(stmt).all()


@app.get('/doctors/stats')
def doctor_stats(db: DB, min_count: int = Query(0, ge=0)):
    stmt = ( select(
        Doctor.id,
        Doctor.full_name,
        func.count(Operation.id).label('operations_count'),
        func.coalesce(func.sum(Operation.cost), 0).label('total_cost')
    )
    .outerjoin(Operation, Doctor.id == Operation.doctor_id)
    .group_by(Doctor.id)
    .having(func.count(Operation.id) >= min_count)
    .order_by(Doctor.id)
    )

    return db.execute(stmt).mappings().all()


@app.get('/doctors/{doctor_id}', response_model=DoctorRead)
def get_doctor(doctor_id: int, db: DB):
    stmt = select(Doctor).options(joinedload(Doctor.department),selectinload(
        Doctor.operations)).where(Doctor.id == doctor_id)
    
    doctor = db.scalar(stmt)

    if doctor is None:
        raise HTTPException(404, 'Doctor not found!')

    return {
        'id': doctor.id,
        'full_name': doctor.full_name,
        'specialization': doctor.specialization,
        'salary': doctor.salary,
        'department_id': doctor.department_id,
        'department': doctor.department,
        'operations_count': doctor.get_operations_count(),
        'total_cost': doctor.get_total_cost()
    }


@app.put('/doctors/{doctor_id}', response_model=DoctorResponse)
def put_doctor(doctor_id: int, data: DoctorUpdate, db: DB):
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        return HTTPException(404, 'Doctor not found!')

    department = db.get(Department, data.department_id)

    if department is None:
        raise HTTPException(404, 'Department not found')

    for key, value in data.model_dump().items():
        setattr(doctor, key, value)

    db.commit()
    db.refresh(doctor)

    return doctor


@app.patch('/doctors/{doctor_id}', response_model=DoctorResponse)
def patch_doctor(doctor_id: int, data: DoctorPartialUpdate, db: DB):
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        raise HTTPException(404, 'Doctor not found!')

    changes = data.model_dump(exclude_unset=True)

    if any(value is None for value in changes.values()):
        raise HTTPException(422, 'Field cannot be null!')

    if 'department_id' in changes:
        department = db.get(Department, changes['department_id'])

        if department is None:
            raise HTTPException(404, 'Department not found')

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


@app.post('/operations', response_model=OperationResponse, status_code=201)
def create_operation(data: OperationCreate, db: DB):
    doctor = db.get(Doctor, data.doctor_id)

    if doctor is None:
        raise HTTPException(404, 'Doctor not found!')
    
    operation = Operation(**data.model_dump())
    db.add(operation)
    db.commit()
    db.refresh(operation)

    return operation


@app.get('/operations', response_model=OperationList)
def list_operation(
    db: DB, 
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    sort_by: str | None = None,
    order: str = 'asc'
    ):
    total = db.scalar(select(func.count(Operation.id)))

    sort_columns = {
        'id': Operation.id,
        'name': Operation.name,
        'cost': Operation.cost,
        'operation_date': Operation.operation_date
    }

    stmt = select(Operation).options(joinedload(Operation.doctor
                    ).joinedload(Doctor.department))

    if sort_by is not None:
        if sort_by not in sort_columns:
            raise HTTPException(400, 'Invalid sort field!')

        if order not in ['asc', 'desc']:
            raise HTTPException(400, 'Invalid sort order!')

        sort_column = sort_columns[sort_by]

        if order == 'desc':
            stmt = stmt.order_by(sort_column.desc())
        else:
            stmt = stmt.order_by(sort_column.asc())

    elif order not in ['asc', 'desc']:
        raise HTTPException(400, 'Invalid sort order!')

    stmt = stmt.limit(size).offset((page - 1) * size)

    operations = db.scalars(stmt).all()
    pages = (total + size - 1) // size

    return {
        'total': total,
        'page': page,
        'size': size, 
        'pages': pages,
        'results': operations
    }


@app.get('/operations/stats')
def operation_stats(db: DB):
    stmt = select(
        func.count(Operation.id),
        func.min(Operation.cost),
        func.max(Operation.cost),
        func.avg(Operation.cost),
        func.sum(Operation.cost)
    )

    count, min_cost, max_cost, avg_cost, total_cost = db.execute(stmt).one()

    return {
        'count': count,
        'min_cost': min_cost,
        'max_cost': max_cost,
        'avg_cost': avg_cost,
        'total_cost': total_cost,
    }


@app.get('/operations/{operation_id}', response_model=OperationResponse)
def get_operation(operation_id: int, db: DB):
    stmt = select(Operation).options(joinedload(Operation.doctor
    ).joinedload(Doctor.department)).where(Operation.id == operation_id)

    operation = db.scalar(stmt)

    if operation is None:
        raise HTTPException(404, 'Operation not found!')

    return operation


@app.put('/operations/{operation_id}', response_model=OperationResponse)
def put_operation(operation_id: int, data: OperationUpdate, db: DB):
    operation = db.get(Operation, operation_id)
    if operation is None:
        raise HTTPException(404, 'Operation not found!')

    doctor = db.get(Doctor, data.doctor_id)

    if doctor is None:
        raise HTTPException(404, 'Doctor not found')
    
    for key, value in data.model_dump().items():
        setattr(operation, key, value)

    db.commit()
    db.refresh(operation)

    return operation


@app.patch('/operations/{operation_id}', response_model=OperationResponse)
def patch_operation(operation_id: int, data: OperationPartialUpdate, db: DB):
    operation = db.get(Operation, operation_id)
    if operation is None:
        raise HTTPException(404, 'Operation not found!')

    changes = data.model_dump(exclude_unset=True)

    if any(value is None for value in changes.values()):
        raise HTTPException(422, 'Field cannot be null!')

    if 'doctor_id' in changes:
        doctor = db.get(Doctor, changes['doctor_id'])

        if doctor is None:
            raise HTTPException(404, 'Doctor not found')
        
    for key, value in changes.items():
        setattr(operation, key, value)

    db.commit()
    db.refresh(operation)

    return operation 


@app.delete('/operations/{operation_id}', status_code=204)
def delete_operation(operation_id: int, db: DB):
    operation = db.get(Operation, operation_id)
    if operation is None:
        raise HTTPException(404, 'Operation not found!')

    db.delete(operation)
    db.commit()

    return None