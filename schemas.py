from pydantic import BaseModel
from typing import Optional
from enum import Enum

class UserRole(str, Enum):
    passenger = "passenger"
    driver = "driver"

class SendOTPRequest(BaseModel):
    phone: str
    role: UserRole
    name: Optional[str] = None

class VerifyOTPRequest(BaseModel):
    phone: str
    otp: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: str

class DriverVehicleRequest(BaseModel):
    car_model: str
    car_number: str
    car_color: str

class TripCreateRequest(BaseModel):
    pickup_location: str
    destination: str
    passenger_count: int = 1

class TripOfferRequest(BaseModel):
    trip_id: str
    offered_price: float
    estimated_arrival_minutes: int

class MessageRequest(BaseModel):
    trip_id: str
    message: str

class RatingRequest(BaseModel):
    trip_id: str
    score: int
    comment: Optional[str] = None
