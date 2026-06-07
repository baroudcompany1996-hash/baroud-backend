from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Float, Enum
from sqlalchemy.orm import relationship
from database import Base
import uuid
import enum
from datetime import datetime

def generate_uuid():
    return str(uuid.uuid4())

class UserRole(str, enum.Enum):
    passenger = "passenger"
    driver = "driver"
    admin = "admin"

class UserStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"
    banned = "banned"

class DriverStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

class TripStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    started = "started"
    finished = "finished"
    cancelled = "cancelled"

class OfferStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=True)
    phone = Column(String, unique=True, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.passenger)
    status = Column(Enum(UserStatus), default=UserStatus.active)
    created_at = Column(DateTime, default=datetime.utcnow)
    driver = relationship("Driver", back_populates="user", uselist=False)

class Driver(Base):
    __tablename__ = "drivers"
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), unique=True)
    car_model = Column(String, nullable=False)
    car_number = Column(String, nullable=False)
    car_color = Column(String, nullable=False)
    approval_status = Column(Enum(DriverStatus), default=DriverStatus.pending)
    is_online = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="driver")

class Trip(Base):
    __tablename__ = "trips"
    id = Column(String, primary_key=True, default=generate_uuid)
    passenger_id = Column(String, ForeignKey("users.id"))
    pickup_location = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    passenger_count = Column(Integer, default=1)
    status = Column(Enum(TripStatus), default=TripStatus.pending)
    created_at = Column(DateTime, default=datetime.utcnow)
    offers = relationship("TripOffer", back_populates="trip")
    messages = relationship("Message", back_populates="trip")

class TripOffer(Base):
    __tablename__ = "trip_offers"
    id = Column(String, primary_key=True, default=generate_uuid)
    trip_id = Column(String, ForeignKey("trips.id"))
    driver_id = Column(String, ForeignKey("users.id"))
    offered_price = Column(Float, nullable=False)
    estimated_arrival_minutes = Column(Integer, nullable=False)
    status = Column(Enum(OfferStatus), default=OfferStatus.pending)
    created_at = Column(DateTime, default=datetime.utcnow)
    trip = relationship("Trip", back_populates="offers")

class Message(Base):
    __tablename__ = "messages"
    id = Column(String, primary_key=True, default=generate_uuid)
    trip_id = Column(String, ForeignKey("trips.id"))
    sender_id = Column(String, ForeignKey("users.id"))
    message = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    trip = relationship("Trip", back_populates="messages")

class Rating(Base):
    __tablename__ = "ratings"
    id = Column(String, primary_key=True, default=generate_uuid)
    trip_id = Column(String, ForeignKey("trips.id"))
    passenger_id = Column(String, ForeignKey("users.id"))
    driver_id = Column(String, ForeignKey("users.id"))
    score = Column(Integer, nullable=False)
    comment = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
