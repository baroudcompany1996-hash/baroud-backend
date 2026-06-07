from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(prefix="/admin", tags=["Admin"])

# 1. عرض كل السائقين
@router.get("/drivers")
def get_all_drivers(db: Session = Depends(get_db)):
    drivers = db.query(models.Driver).all()
    result = []
    for d in drivers:
        user = db.query(models.User).filter(models.User.id == d.user_id).first()
        result.append({
            "driver_id": d.id,
            "name": user.name if user else "غير معروف",
            "phone": user.phone if user else "",
            "car_model": d.car_model,
            "car_number": d.car_number,
            "car_color": d.car_color,
            "status": d.approval_status,
            "is_online": d.is_online
        })
    return result

# 2. السائقين المنتظرين الموافقة
@router.get("/drivers/pending")
def get_pending_drivers(db: Session = Depends(get_db)):
    drivers = db.query(models.Driver).filter(models.Driver.approval_status == "pending").all()
    result = []
    for d in drivers:
        user = db.query(models.User).filter(models.User.id == d.user_id).first()
        result.append({
            "driver_id": d.id,
            "name": user.name if user else "غير معروف",
            "phone": user.phone if user else "",
            "car_model": d.car_model,
            "car_number": d.car_number
        })
    return result

# 3. الموافقة على سائق
@router.post("/drivers/{driver_id}/approve")
def approve_driver(driver_id: str, db: Session = Depends(get_db)):
    driver = db.query(models.Driver).filter(models.Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    driver.approval_status = "approved"
    db.commit()
    return {"message": "تم قبول السائق ✅"}

# 4. رفض سائق
@router.post("/drivers/{driver_id}/reject")
def reject_driver(driver_id: str, db: Session = Depends(get_db)):
    driver = db.query(models.Driver).filter(models.Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    driver.approval_status = "rejected"
    db.commit()
    return {"message": "تم رفض السائق ❌"}

# 5. عرض كل المستخدمين
@router.get("/users")
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return [
        {"id": u.id, "name": u.name, "phone": u.phone, "role": u.role, "status": u.status}
        for u in users
    ]

# 6. عرض كل الرحلات
@router.get("/trips")
def get_all_trips(db: Session = Depends(get_db)):
    trips = db.query(models.Trip).all()
    return [
        {
            "trip_id": t.id,
            "pickup": t.pickup_location,
            "destination": t.destination,
            "status": t.status,
            "created_at": t.created_at
        }
        for t in trips
    ]

# 7. إحصائيات
@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total_users = db.query(models.User).count()
    total_drivers = db.query(models.Driver).count()
    approved_drivers = db.query(models.Driver).filter(models.Driver.approval_status == "approved").count()
    total_trips = db.query(models.Trip).count()
    finished_trips = db.query(models.Trip).filter(models.Trip.status == "finished").count()
    return {
        "total_users": total_users,
        "total_drivers": total_drivers,
        "approved_drivers": approved_drivers,
        "total_trips": total_trips,
        "finished_trips": finished_trips
    }
