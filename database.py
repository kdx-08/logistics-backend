from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def seed_dummy_data():
    db = SessionLocal()
    try:
        from models import Driver, Truck, Trip
        
        if db.query(Driver).count() == 0:
            print("Seeding dummy logistics data...")
            
            drivers = [
                Driver(name="John Doe", license_number="DL-12345", phone="555-0101", status="ACTIVE"),
                Driver(name="Jane Smith", license_number="DL-67890", phone="555-0102", status="ACTIVE"),
                Driver(name="Michael Johnson", license_number="DL-11223", phone="555-0103", status="ACTIVE"),
                Driver(name="Sarah Williams", license_number="DL-44556", phone="555-0104", status="ACTIVE"),
            ]
            db.add_all(drivers)
            db.commit()
            
            for d in drivers:
                db.refresh(d)
            
            trucks = [
                Truck(plate_number="TRK-A100", model="Volvo FH16", capacity="25 Tons", status="IDLE", current_driver_id=drivers[0].id),
                Truck(plate_number="TRK-B200", model="Scania S650", capacity="22 Tons", status="BUSY", current_driver_id=drivers[1].id),
                Truck(plate_number="TRK-C300", model="Freightliner Cascadia", capacity="28 Tons", status="IDLE", current_driver_id=drivers[2].id),
                Truck(plate_number="TRK-D400", model="Peterbilt 579", capacity="20 Tons", status="MAINTENANCE", current_driver_id=None),
            ]
            db.add_all(trucks)
            db.commit()
            
            for t in trucks:
                db.refresh(t)

            from datetime import datetime, timedelta
            now = datetime.utcnow()
            
            trips = [
                Trip(
                    truck_id=trucks[0].id,
                    driver_id=drivers[0].id,
                    start_location="Chicago, IL",
                    end_location="Detroit, MI",
                    start_time=now - timedelta(days=2),
                    end_time=now - timedelta(days=2, hours=19),
                    status="COMPLETED"
                ),
                Trip(
                    truck_id=trucks[1].id,
                    driver_id=drivers[1].id,
                    start_location="Dallas, TX",
                    end_location="Houston, TX",
                    start_time=now - timedelta(days=1),
                    end_time=now - timedelta(days=1, hours=20),
                    status="COMPLETED"
                ),
                Trip(
                    truck_id=trucks[1].id,
                    driver_id=drivers[1].id,
                    start_location="Houston, TX",
                    end_location="New Orleans, LA",
                    start_time=now - timedelta(hours=4),
                    end_time=None,
                    status="ONGOING"
                )
            ]
            db.add_all(trips)
            db.commit()
            print("Database seeding completed.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()
