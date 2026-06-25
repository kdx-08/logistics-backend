import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine, Base, seed_dummy_data
from routers import drivers, trucks, trips, receipts, auth

Base.metadata.create_all(bind=engine)

seed_dummy_data()

app = FastAPI(title="Logistics Management System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(drivers.router)
app.include_router(trucks.router)
app.include_router(trips.router)
app.include_router(receipts.router)

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BACKEND_DIR, "uploads", "receipts")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static/receipts", StaticFiles(directory=STATIC_DIR), name="receipts")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Logistics Management API. Use /docs to view interactive documentation."}
