from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base

class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    license_number = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())

    trucks = relationship("Truck", back_populates="current_driver", foreign_keys="[Truck.current_driver_id]")
    trips = relationship("Trip", back_populates="driver")
    receipts = relationship("Receipt", back_populates="driver")

class Truck(Base):
    __tablename__ = "trucks"

    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String, unique=True, index=True, nullable=False)
    model = Column(String, nullable=False)
    capacity = Column(String, nullable=False)
    status = Column(String, default="IDLE")  # IDLE, BUSY, MAINTENANCE
    current_driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    current_driver = relationship("Driver", back_populates="trucks", foreign_keys=[current_driver_id])
    trips = relationship("Trip", back_populates="truck")
    receipts = relationship("Receipt", back_populates="truck")

class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    truck_id = Column(Integer, ForeignKey("trucks.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=False)
    start_location = Column(String, nullable=False)
    end_location = Column(String, nullable=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    status = Column(String, default="ONGOING")  # ONGOING, COMPLETED
    created_at = Column(DateTime, server_default=func.now())

    truck = relationship("Truck", back_populates="trips")
    driver = relationship("Driver", back_populates="trips")

class Receipt(Base):
    __tablename__ = "receipts"

    id = Column(Integer, primary_key=True, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=False)
    truck_id = Column(Integer, ForeignKey("trucks.id"), nullable=True)
    image_path = Column(String, nullable=False)
    uploaded_at = Column(DateTime, server_default=func.now())

    driver = relationship("Driver", back_populates="receipts")
    truck = relationship("Truck", back_populates="receipts")
