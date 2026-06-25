from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class DriverBase(BaseModel):
    name: str
    license_number: str
    phone: str
    status: str = "ACTIVE"

class DriverCreate(DriverBase):
    pass

class DriverUpdate(BaseModel):
    name: Optional[str] = None
    license_number: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None

class DriverOut(DriverBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class TruckBase(BaseModel):
    plate_number: str
    model: str
    capacity: str
    status: str = "IDLE"
    current_driver_id: Optional[int] = None

class TruckCreate(TruckBase):
    pass

class TruckUpdate(BaseModel):
    plate_number: Optional[str] = None
    model: Optional[str] = None
    capacity: Optional[str] = None
    status: Optional[str] = None
    current_driver_id: Optional[int] = None

class TruckOut(TruckBase):
    id: int
    created_at: datetime
    current_driver: Optional[DriverOut] = None

    class Config:
        from_attributes = True

class TripBase(BaseModel):
    truck_id: int
    driver_id: int
    start_location: str
    end_location: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str = "ONGOING"

class TripCreate(BaseModel):
    truck_id: int
    driver_id: int
    start_location: str
    start_time: datetime

class TripEnd(BaseModel):
    end_location: str
    end_time: datetime

class TripOut(BaseModel):
    id: int
    truck_id: int
    driver_id: int
    start_location: str
    end_location: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str
    created_at: datetime
    truck: Optional[TruckBase] = None
    driver: Optional[DriverBase] = None

    class Config:
        from_attributes = True

class ReceiptOut(BaseModel):
    id: int
    driver_id: int
    driver_name: Optional[str] = None
    truck_id: Optional[int] = None
    plate_number: Optional[str] = None
    image_url: str
    uploaded_at: datetime

    class Config:
        from_attributes = True
