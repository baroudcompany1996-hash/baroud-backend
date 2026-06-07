from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas

router = APIRouter(prefix="/trips", tags=["Trips"])

@router.post("/create")
def create_trip(request: schemas.TripCreateRequest, passenger_id: str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == passenger_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    trip = models.Trip(
        passenger_id=passenger_id,
        pickup_location=request.pickup_location,
        destination=request.destination,
        passenger_count=request.passenger_count
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return {"trip_id": trip.id, "status": trip.status, "message": "تم إنشاء طلب الرحلة"}

@router.get("/available")
def get_available_trips(db: Session = Depends(get_db)):
    trips = db.query(models.Trip).filter(models.Trip.status == "pending").all()
    return [{"trip_id": t.id, "pickup": t.pickup_location, "destination": t.destination, "passengers": t.passenger_count} for t in trips]

@router.post("/offer")
def make_offer(request: schemas.TripOfferRequest, driver_id: str, db: Session = Depends(get_db)):
    trip = db.query(models.Trip).filter(models.Trip.id == request.trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    if trip.status != "pending":
        raise HTTPException(status_code=400, detail="Trip not available")
    driver = db.query(models.Driver).filter(models.Driver.user_id == driver_id).first()
    if not driver or driver.approval_status != "approved":
        raise HTTPException(status_code=403, detail="Driver not approved")
    offer = models.TripOffer(
        trip_id=request.trip_id,
        driver_id=driver_id,
        offered_price=request.offered_price,
        estimated_arrival_minutes=request.estimated_arrival_minutes
    )
    db.add(offer)
    db.commit()
    db.refresh(offer)
    return {"offer_id": offer.id, "message": "تم إرسال العرض"}

@router.get("/{trip_id}/offers")
def get_trip_offers(trip_id: str, db: Session = Depends(get_db)):
    offers = db.query(models.TripOffer).filter(models.TripOffer.trip_id == trip_id).all()
    result = []
    for o in offers:
        driver_user = db.query(models.User).filter(models.User.id == o.driver_id).first()
        result.append({"offer_id": o.id, "driver_name": driver_user.name if driver_user else "سائق", "price": o.offered_price, "arrival_minutes": o.estimated_arrival_minutes})
    return result

@router.post("/accept-offer")
def accept_offer(offer_id: str, db: Session = Depends(get_db)):
    offer = db.query(models.TripOffer).filter(models.TripOffer.id == offer_id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    offer.status = "accepted"
    db.query(models.TripOffer).filter(models.TripOffer.trip_id == offer.trip_id, models.TripOffer.id != offer_id).update({"status": "rejected"})
    trip = db.query(models.Trip).filter(models.Trip.id == offer.trip_id).first()
    trip.status = "accepted"
    db.commit()
    return {"message": "تم قبول العرض!"}

@router.post("/{trip_id}/finish")
def finish_trip(trip_id: str, db: Session = Depends(get_db)):
    trip = db.query(models.Trip).filter(models.Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    trip.status = "finished"
    db.commit()
    return {"message": "انتهت الرحلة بنجاح!"}
