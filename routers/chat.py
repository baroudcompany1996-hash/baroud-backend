from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from database import get_db
import models
from typing import Dict, List

router = APIRouter(prefix="/chat", tags=["Chat"])

# هذا القاموس يحفظ كل الاتصالات المفتوحة
# مثل: {"trip_123": [websocket_بلال, websocket_أحمد]}
active_connections: Dict[str, List[WebSocket]] = {}

@router.websocket("/ws/{trip_id}/{user_id}")
async def chat_websocket(trip_id: str, user_id: str, websocket: WebSocket, db: Session = Depends(get_db)):
    # 1. نقبل الاتصال
    await websocket.accept()
    
    # 2. نضيف المستخدم لغرفة الرحلة
    if trip_id not in active_connections:
        active_connections[trip_id] = []
    active_connections[trip_id].append(websocket)
    
    print(f"✅ {user_id} انضم لشات الرحلة {trip_id}")
    
    try:
        while True:
            # 3. ننتظر رسالة من المستخدم
            message = await websocket.receive_text()
            
            # 4. نحفظ الرسالة في قاعدة البيانات
            new_message = models.Message(
                trip_id=trip_id,
                sender_id=user_id,
                message=message
            )
            db.add(new_message)
            db.commit()
            
            # 5. نبعث الرسالة لكل المتصلين في نفس الرحلة
            for connection in active_connections[trip_id]:
                await connection.send_text(f"{user_id}: {message}")
                
    except WebSocketDisconnect:
        # 6. لما يقطع الاتصال، نحذفه من القائمة
        active_connections[trip_id].remove(websocket)
        print(f"❌ {user_id} غادر شات الرحلة {trip_id}")

# API عادي لجلب سجل الرسائل
@router.get("/{trip_id}/messages")
def get_messages(trip_id: str, db: Session = Depends(get_db)):
    messages = db.query(models.Message).filter(
        models.Message.trip_id == trip_id
    ).all()
    return [
        {
            "sender_id": m.sender_id,
            "message": m.message,
            "time": m.created_at
        }
        for m in messages
    ]
