from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os
from pydantic import BaseModel
from typing import List, Optional

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@db:5432/app_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Client(Base):
    __tablename__ = "clients"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    time_records = relationship("TimeRecord", back_populates="client")

class TimeRecord(Base):
    __tablename__ = "time_records"
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    action_type = Column(String(50), default="record")
    details = Column(Text, default="")
    client = relationship("Client", back_populates="time_records")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Time DB API", version="1.0.0")

class TimeRecordCreate(BaseModel):
    client_name: str
    action_type: Optional[str] = "record"
    details: Optional[str] = ""

class TimeRecordResponse(BaseModel):
    id: int
    timestamp: datetime
    client_name: str
    action_type: str
    details: str

    class Config:
        from_attributes = True

class ClientResponse(BaseModel):
    id: int
    name: str
    created_at: datetime

@app.post("/time", response_model=TimeRecordResponse)
async def record_time(record: TimeRecordCreate):
    db = SessionLocal()
    try:
        client = db.query(Client).filter(Client.name == record.client_name).first()
        if not client:
            client = Client(name=record.client_name)
            db.add(client)
            db.commit()
            db.refresh(client)
        
        time_record = TimeRecord(
            client_id=client.id,
            action_type=record.action_type,
            details=record.details
        )
        db.add(time_record)
        db.commit()
        db.refresh(time_record)
        
        return {
            "id": time_record.id,
            "timestamp": time_record.timestamp,
            "client_name": client.name,
            "action_type": time_record.action_type,
            "details": time_record.details
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.get("/times", response_model=List[TimeRecordResponse])
async def get_times(limit: int = 100):
    db = SessionLocal()
    try:
        records = db.query(TimeRecord).join(Client).order_by(TimeRecord.timestamp.desc()).limit(limit).all()
        return [
            {
                "id": r.id,
                "timestamp": r.timestamp,
                "client_name": r.client.name,
                "action_type": r.action_type,
                "details": r.details
            }
            for r in records
        ]
    finally:
        db.close()

@app.get("/clients", response_model=List[ClientResponse])
async def get_clients():
    db = SessionLocal()
    try:
        clients = db.query(Client).all()
        return [{"id": c.id, "name": c.name, "created_at": c.created_at} for c in clients]
    finally:
        db.close()

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "service": "backend", 
        "timestamp": datetime.utcnow(),
        "database_url": DATABASE_URL
    }

@app.get("/")
async def root():
    return {
        "message": "Time DB API", 
        "version": "1.0.0",
        "endpoints": {
            "documentation": "/docs",
            "health": "/health",
            "record_time": "/time (POST)",
            "get_times": "/times (GET)",
            "get_clients": "/clients (GET)"
        }
    }