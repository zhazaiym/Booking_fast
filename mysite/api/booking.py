from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.models import Booking, UserProfile, Hotel, Room
from mysite.database.schema import BookingInputSchema, BookingOutSchema
from mysite.database.db import SessionLocal
from datetime import date

booking_router = APIRouter(prefix='/bookings', tags=['Booking CRUD'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@booking_router.get('/', response_model=List[BookingOutSchema])
async def list_booking(db: Session = Depends(get_db)):
    return db.query(Booking).all()


@booking_router.get('/{booking_id}/', response_model=BookingOutSchema)
async def detail_booking(booking_id: int, db: Session = Depends(get_db)):
    booking_db = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking_db:
        raise HTTPException(detail='Мындай брондоо жок', status_code=404)
    return booking_db


@booking_router.post('/', response_model=BookingOutSchema)
async def create_booking(booking: BookingInputSchema, db: Session = Depends(get_db)):
    existing_user = db.query(UserProfile).filter(
        UserProfile.id == booking.user_id
    ).first()
    if not existing_user:
        raise HTTPException(
            detail='Мындай колдонуучу жок',
            status_code=404
        )

    existing_hotel = db.query(Hotel).filter(
        Hotel.id == booking.hotel_id
    ).first()
    if not existing_hotel:
        raise HTTPException(
            detail='Мындай отель жок',
            status_code=404
        )

    existing_room = db.query(Room).filter(
        Room.id == booking.room_id
    ).first()
    if not existing_room:
        raise HTTPException(
            detail='Мындай бөлмө жок',
            status_code=404
        )

    if existing_room.hotel_id != booking.hotel_id:
        raise HTTPException(
            detail='Бул бөлмө тандалган отелге таандык эмес',
            status_code=400
        )

    if existing_room.room_status != 'Свободен':
        raise HTTPException(
            detail='Бөлмө бош эмес',
            status_code=400
        )

    if booking.check_in < date.today():
        raise HTTPException(
            detail='Кирүү датасы бүгүнкү күндөн мурун болбошу керек',
            status_code=400
        )

    if booking.check_out <= booking.check_in:
        raise HTTPException(
            detail='Чыгуу датасы кирүү датасынан кийин болушу керек',
            status_code=400
        )

    booking_db = Booking(**booking.dict())
    db.add(booking_db)

    existing_room.room_status = 'Забронирован'

    db.commit()
    db.refresh(booking_db)
    return booking_db


@booking_router.put('/{booking_id}/', response_model=dict)
async def update_booking(
        booking_id: int,
        booking: BookingInputSchema,
        db: Session = Depends(get_db)
):
    booking_db = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking_db:
        raise HTTPException(status_code=404, detail='Мындай брондоо жок')

    if booking.check_out <= booking.check_in:
        raise HTTPException(
            detail='Чыгуу датасы кирүү датасынан кийин болушу керек',
            status_code=400
        )

    for key, value in booking.dict().items():
        setattr(booking_db, key, value)

    db.commit()
    db.refresh(booking_db)
    return {'message': 'Брондоо өзгөртүлдү'}


@booking_router.delete('/{booking_id}/', response_model=dict)
async def delete_booking(booking_id: int, db: Session = Depends(get_db)):
    booking_db = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking_db:
        raise HTTPException(
            detail='Мындай брондоо жок',
            status_code=404
        )

    room_db = db.query(Room).filter(Room.id == booking_db.room_id).first()
    if room_db:
        room_db.room_status = 'Свободен'

    db.delete(booking_db)
    db.commit()
    return {'message': 'Брондоо өчүрүлдү'}
