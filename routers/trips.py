from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/trips", tags=["trips"])

@router.get("/", response_model=List[schemas.TripOut])
def get_trips(db: Session = Depends(get_db)):
    return db.query(models.Trip).order_by(models.Trip.start_time.desc()).all()

@router.post("/start", response_model=schemas.TripOut, status_code=status.HTTP_201_CREATED)
def start_trip(trip: schemas.TripCreate, db: Session = Depends(get_db)):
    db_truck = db.query(models.Truck).filter(models.Truck.id == trip.truck_id).first()
    if not db_truck:
        raise HTTPException(status_code=404, detail="Truck not found")
        
    db_driver = db.query(models.Driver).filter(models.Driver.id == trip.driver_id).first()
    if not db_driver:
        raise HTTPException(status_code=404, detail="Driver not found")
        
    existing_trip = db.query(models.Trip).filter(
        models.Trip.truck_id == trip.truck_id,
        models.Trip.status == "ONGOING"
    ).first()
    if existing_trip:
        raise HTTPException(status_code=400, detail="Truck is already on an active trip")

    db_trip = models.Trip(
        truck_id=trip.truck_id,
        driver_id=trip.driver_id,
        start_location=trip.start_location,
        start_time=trip.start_time,
        status="ONGOING"
    )
    db.add(db_trip)
    
    db_truck.status = "BUSY"
    
    db.commit()
    db.refresh(db_trip)
    return db_trip

@router.post("/{trip_id}/end", response_model=schemas.TripOut)
def end_trip(trip_id: int, trip_end: schemas.TripEnd, db: Session = Depends(get_db)):
    db_trip = db.query(models.Trip).filter(models.Trip.id == trip_id).first()
    if not db_trip:
        raise HTTPException(status_code=404, detail="Trip not found")
        
    if db_trip.status != "ONGOING":
        raise HTTPException(status_code=400, detail="Trip is already completed or cancelled")

    db_trip.end_location = trip_end.end_location
    db_trip.end_time = trip_end.end_time
    db_trip.status = "COMPLETED"
    
    db_truck = db.query(models.Truck).filter(models.Truck.id == db_trip.truck_id).first()
    if db_truck:
        db_truck.status = "IDLE"
        
    db.commit()
    db.refresh(db_trip)
    return db_trip
