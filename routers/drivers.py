from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/drivers", tags=["drivers"])

@router.get("/", response_model=List[schemas.DriverOut])
def get_drivers(db: Session = Depends(get_db)):
    return db.query(models.Driver).order_by(models.Driver.name).all()

@router.post("/", response_model=schemas.DriverOut, status_code=status.HTTP_201_CREATED)
def create_driver(driver: schemas.DriverCreate, db: Session = Depends(get_db)):
    db_driver = models.Driver(
        name=driver.name,
        license_number=driver.license_number,
        phone=driver.phone,
        status=driver.status
    )
    db.add(db_driver)
    db.commit()
    db.refresh(db_driver)
    return db_driver

@router.put("/{driver_id}", response_model=schemas.DriverOut)
def update_driver(driver_id: int, driver_data: schemas.DriverUpdate, db: Session = Depends(get_db)):
    db_driver = db.query(models.Driver).filter(models.Driver.id == driver_id).first()
    if not db_driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    if driver_data.name is not None:
        db_driver.name = driver_data.name
    if driver_data.license_number is not None:
        db_driver.license_number = driver_data.license_number
    if driver_data.phone is not None:
        db_driver.phone = driver_data.phone
    if driver_data.status is not None:
        db_driver.status = driver_data.status
        
    db.commit()
    db.refresh(db_driver)
    return db_driver

@router.delete("/{driver_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_driver(driver_id: int, db: Session = Depends(get_db)):
    db_driver = db.query(models.Driver).filter(models.Driver.id == driver_id).first()
    if not db_driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    assigned_trucks = db.query(models.Truck).filter(models.Truck.current_driver_id == driver_id).all()
    for truck in assigned_trucks:
        truck.current_driver_id = None
        if truck.status == "BUSY":
            truck.status = "IDLE"
            
    db.delete(db_driver)
    db.commit()
    return None
