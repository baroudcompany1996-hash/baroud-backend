from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas
from datetime import datetime, timedelta
from jose import jwt
import os, random
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(prefix="/auth", tags=["Authentication"])

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

otp_store = {}

def create_token(user_id: str, role: str):
    expire = datetime.utcnow() + timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")))
    return jwt.encode({"sub": user_id, "role": role, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/send-otp")
def send_otp(request: schemas.SendOTPRequest, db: Session = Depends(get_db)):
    otp = str(random.randint(1000, 9999))
    otp_store[request.phone] = {"otp": otp, "role": request.role, "name": request.name}
    print(f"OTP for {request.phone}: {otp}")
    return {"message": "OTP sent", "dev_otp": otp}

@router.post("/verify-otp", response_model=schemas.TokenResponse)
def verify_otp(request: schemas.VerifyOTPRequest, db: Session = Depends(get_db)):
    stored = otp_store.get(request.phone)
    if not stored or stored["otp"] != request.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    user = db.query(models.User).filter(models.User.phone == request.phone).first()
    if not user:
        user = models.User(
            phone=request.phone,
            name=stored.get("name"),
            role=stored["role"]
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    if user.role == "driver":
        driver = db.query(models.Driver).filter(models.Driver.user_id == user.id).first()
        if not driver:
            token = create_token(user.id, user.role)
            return {"access_token": token, "role": user.role, "user_id": user.id, "needs_vehicle": True}
    
    del otp_store[request.phone]
    token = create_token(user.id, user.role)
    return {"access_token": token, "role": user.role, "user_id": user.id}

@router.post("/driver/vehicle")
def add_vehicle(request: schemas.DriverVehicleRequest, db: Session = Depends(get_db)):
    return {"message": "Vehicle added - implement with token auth"}
