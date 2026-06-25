from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/trucks", tags=["trucks"])

class DriverAssignRequest(BaseModel):
    driver_id: int

@router.get("/", response_model=List[schemas.TruckOut])
def get_trucks(db: Session = Depends(get_db)):
    return db.query(models.Truck).order_by(models.Truck.plate_number).all()

@router.post("/", response_model=schemas.TruckOut, status_code=status.HTTP_201_CREATED)
def create_truck(truck: schemas.TruckCreate, db: Session = Depends(get_db)):
    db_truck = models.Truck(
        plate_number=truck.plate_number,
        model=truck.model,
        capacity=truck.capacity,
        status=truck.status,
        current_driver_id=truck.current_driver_id
    )
    db.add(db_truck)
    db.commit()
    db.refresh(db_truck)
    return db_truck

@router.put("/{truck_id}", response_model=schemas.TruckOut)
def update_truck(truck_id: int, truck_data: schemas.TruckUpdate, db: Session = Depends(get_db)):
    db_truck = db.query(models.Truck).filter(models.Truck.id == truck_id).first()
    if not db_truck:
        raise HTTPException(status_code=404, detail="Truck not found")
    
    if truck_data.plate_number is not None:
        db_truck.plate_number = truck_data.plate_number
    if truck_data.model is not None:
        db_truck.model = truck_data.model
    if truck_data.capacity is not None:
        db_truck.capacity = truck_data.capacity
    if truck_data.status is not None:
        db_truck.status = truck_data.status
    if truck_data.current_driver_id is not None:
        db_truck.current_driver_id = truck_data.current_driver_id
        
    db.commit()
    db.refresh(db_truck)
    return db_truck

@router.delete("/{truck_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_truck(truck_id: int, db: Session = Depends(get_db)):
    db_truck = db.query(models.Truck).filter(models.Truck.id == truck_id).first()
    if not db_truck:
        raise HTTPException(status_code=404, detail="Truck not found")
        
    db.delete(db_truck)
    db.commit()
    return None

@router.post("/{truck_id}/assign", response_model=schemas.TruckOut)
def assign_driver(truck_id: int, request: DriverAssignRequest, db: Session = Depends(get_db)):
    db_truck = db.query(models.Truck).filter(models.Truck.id == truck_id).first()
    if not db_truck:
        raise HTTPException(status_code=404, detail="Truck not found")
        
    db_driver = db.query(models.Driver).filter(models.Driver.id == request.driver_id).first()
    if not db_driver:
        raise HTTPException(status_code=404, detail="Driver not found")
        
    if db_driver.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Cannot assign an inactive driver")

    other_trucks = db.query(models.Truck).filter(models.Truck.current_driver_id == request.driver_id).all()
    for ot in other_trucks:
        ot.current_driver_id = None
        if ot.status == "BUSY":
            ot.status = "IDLE"

    db_truck.current_driver_id = request.driver_id
    db.commit()
    db.refresh(db_truck)
    return db_truck

@router.post("/{truck_id}/unassign", response_model=schemas.TruckOut)
def unassign_driver(truck_id: int, db: Session = Depends(get_db)):
    db_truck = db.query(models.Truck).filter(models.Truck.id == truck_id).first()
    if not db_truck:
        raise HTTPException(status_code=404, detail="Truck not found")
        
    db_truck.current_driver_id = None
    if db_truck.status == "BUSY":
        db_truck.status = "IDLE"
        
    db.commit()
    db.refresh(db_truck)
    return db_truck
