from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.models import Room, Hotel
from mysite.database.schema import RoomInputSchema, RoomOutSchema
from mysite.database.db import SessionLocal

room_router = APIRouter(prefix='/rooms', tags=['Room CRUD'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@room_router.get('/', response_model=List[RoomOutSchema])
async def list_room(db: Session = Depends(get_db)):
    return db.query(Room).all()


@room_router.get('/{room_id}/', response_model=RoomOutSchema)
async def detail_room(room_id: int, db: Session = Depends(get_db)):
    room_db = db.query(Room).filter(Room.id == room_id).first()
    if not room_db:
        raise HTTPException(detail='Мындай бөлмө жок', status_code=404)
    return room_db


@room_router.post('/', response_model=RoomOutSchema)
async def create_room(room: RoomInputSchema, db: Session = Depends(get_db)):
    existing_hotel = db.query(Hotel).filter(
        Hotel.id == room.hotel_id
    ).first()
    if not existing_hotel:
        raise HTTPException(
            detail='Мындай отель жок',
            status_code=404
        )

    existing_room = db.query(Room).filter(
        Room.hotel_id == room.hotel_id,
        Room.room_number == room.room_number
    ).first()
    if existing_room:
        raise HTTPException(
            detail='Бул бөлмө номери мурда катталган',
            status_code=400
        )

    room_db = Room(**room.dict())
    db.add(room_db)
    db.commit()
    db.refresh(room_db)
    return room_db


@room_router.put('/{room_id}/', response_model=dict)
async def update_room(
        room_id: int,
        room: RoomInputSchema,
        db: Session = Depends(get_db)
):
    room_db = db.query(Room).filter(Room.id == room_id).first()
    if not room_db:
        raise HTTPException(status_code=404, detail='Мындай бөлмө жок')

    for key, value in room.dict().items():
        setattr(room_db, key, value)

    db.commit()
    db.refresh(room_db)
    return {'message': 'Бөлмө өзгөртүлдү'}


@room_router.delete('/{room_id}/', response_model=dict)
async def delete_room(room_id: int, db: Session = Depends(get_db)):
    room_db = db.query(Room).filter(Room.id == room_id).first()
    if not room_db:
        raise HTTPException(
            detail='Мындай бөлмө жок',
            status_code=404
        )

    db.delete(room_db)
    db.commit()
    return {'message': 'Бөлмө өчүрүлдү'}
