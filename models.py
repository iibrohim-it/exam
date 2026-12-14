from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from sqlalchemy import String, Integer, Numeric, ForeignKey, DateTime, Text
from decimal import Decimal


class Department(Base):
    __tablename__ = 'departments'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    floor: Mapped[int] = mapped_column(Integer)
    budget: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    doctors: Mapped[list['Doctor']] = relationship(back_populates='department')


class Doctor(Base):
    __tablename__ = 'doctors'

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255))
    specialization: Mapped[str] = mapped_column(String(255))
    salary: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    department_id: Mapped[int] = mapped_column(ForeignKey('departments.id'))

    department: Mapped['Department'] = relationship(back_populates='doctors')
    operations: Mapped[list['Operation']] = relationship(back_populates='doctor')

    def get_operations_count(self):
        return len(self.operations)

    def get_total_cost(self):
        return sum((operation.cost for operation in self.operations), Decimal('0.00'))


class Operation(Base):
    __tablename__ = 'operations'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    operation_date: Mapped[datetime] = mapped_column(DateTime)
    cost: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey('doctors.id'))

    doctor: Mapped['Doctor'] = relationship(back_populates='operations')
