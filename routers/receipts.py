import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/receipts", tags=["receipts"])

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BACKEND_DIR, "uploads", "receipts")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/", response_model=List[schemas.ReceiptOut])
def get_receipts(db: Session = Depends(get_db)):
    receipts = db.query(models.Receipt).order_by(models.Receipt.uploaded_at.desc()).all()
    
    out_receipts = []
    for r in receipts:
        driver = db.query(models.Driver).filter(models.Driver.id == r.driver_id).first()
        truck = db.query(models.Truck).filter(models.Truck.id == r.truck_id).first() if r.truck_id else None
        
        filename = os.path.basename(r.image_path)
        image_url = f"/static/receipts/{filename}"
        
        out_receipts.append(schemas.ReceiptOut(
            id=r.id,
            driver_id=r.driver_id,
            driver_name=driver.name if driver else "Unknown Driver",
            truck_id=r.truck_id,
            plate_number=truck.plate_number if truck else "N/A",
            image_url=image_url,
            uploaded_at=r.uploaded_at
        ))
        
    return out_receipts

@router.post("/upload", response_model=schemas.ReceiptOut, status_code=status.HTTP_201_CREATED)
def upload_receipt(
    driver_id: int = Form(...),
    truck_id: Optional[int] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    db_driver = db.query(models.Driver).filter(models.Driver.id == driver_id).first()
    if not db_driver:
        raise HTTPException(status_code=404, detail="Driver not found")
        
    if truck_id:
        db_truck = db.query(models.Truck).filter(models.Truck.id == truck_id).first()
        if not db_truck:
            raise HTTPException(status_code=404, detail="Truck not found")
    
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in [".jpg", ".jpeg", ".png", ".webp", ".pdf"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Only images (JPG, PNG, WEBP) are allowed.")

    unique_filename = f"{uuid.uuid4()}{file_ext}"
    dest_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    try:
        with open(dest_path, "wb") as buffer:
            buffer.write(file.file.read())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save receipt image: {str(e)}")

    db_receipt = models.Receipt(
        driver_id=driver_id,
        truck_id=truck_id,
        image_path=dest_path
    )
    db.add(db_receipt)
    db.commit()
    db.refresh(db_receipt)

    driver = db.query(models.Driver).filter(models.Driver.id == db_receipt.driver_id).first()
    truck = db.query(models.Truck).filter(models.Truck.id == db_receipt.truck_id).first() if db_receipt.truck_id else None
    
    return schemas.ReceiptOut(
        id=db_receipt.id,
        driver_id=db_receipt.driver_id,
        driver_name=driver.name if driver else "Unknown Driver",
        truck_id=db_receipt.truck_id,
        plate_number=truck.plate_number if truck else "N/A",
        image_url=f"/static/receipts/{unique_filename}",
        uploaded_at=db_receipt.uploaded_at
    )
