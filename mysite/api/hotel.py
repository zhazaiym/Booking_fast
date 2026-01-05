from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.models import Hotel, Country, City, UserProfile
from mysite.database.schema import HotelInputSchema, HotelOutSchema
from mysite.database.db import SessionLocal

hotel_router = APIRouter(prefix='/hotels', tags=['Hotel CRUD'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@hotel_router.get('/', response_model=List[HotelOutSchema])
async def list_hotel(db: Session = Depends(get_db)):
    return db.query(Hotel).all()


@hotel_router.get('/{hotel_id}/', response_model=HotelOutSchema)
async def detail_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel_db = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel_db:
        raise HTTPException(detail='Мындай отель жок', status_code=404)
    return hotel_db


@hotel_router.post('/', response_model=HotelOutSchema)
async def create_hotel(hotel: HotelInputSchema, db: Session = Depends(get_db)):
    existing_country = db.query(Country).filter(
        Country.id == hotel.country_id
    ).first()
    if not existing_country:
        raise HTTPException(
            detail='Мындай өлкө жок',
            status_code=404
        )

    existing_city = db.query(City).filter(
        City.id == hotel.city_id
    ).first()
    if not existing_city:
        raise HTTPException(
            detail='Мындай шаар жок',
            status_code=404
        )

    if hotel.owner_id:
        existing_owner = db.query(UserProfile).filter(
            UserProfile.id == hotel.owner_id
        ).first()
        if not existing_owner:
            raise HTTPException(
                detail='Мындай колдонуучу жок',
                status_code=404
            )
        if existing_owner.user_role != 'owner':
            raise HTTPException(
                detail='Колдонуучу owner болушу керек',
                status_code=400
            )

    if hotel.hotel_stars < 1 or hotel.hotel_stars > 10:
        raise HTTPException(
            detail='Жылдыздар 1 менен 10 ортосунда болушу керек',
            status_code=400
        )

    existing_hotel = db.query(Hotel).filter(
        Hotel.hotel_name == hotel.hotel_name,
        Hotel.city_id == hotel.city_id
    ).first()
    if existing_hotel:
        raise HTTPException(
            detail='Бул шаарда мындай аталыштагы отель мурда катталган',
            status_code=400
        )

    hotel_db = Hotel(**hotel.dict())
    db.add(hotel_db)
    db.commit()
    db.refresh(hotel_db)
    return hotel_db


@hotel_router.put('/{hotel_id}/', response_model=dict)
async def update_hotel(
        hotel_id: int,
        hotel: HotelInputSchema,
        db: Session = Depends(get_db)
):
    hotel_db = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel_db:
        raise HTTPException(status_code=404, detail='Мындай отель жок')

    if hotel.hotel_stars < 1 or hotel.hotel_stars > 10:
        raise HTTPException(
            detail='Жылдыздар 1 менен 10 ортосунда болушу керек',
            status_code=400
        )

    for key, value in hotel.dict().items():
        setattr(hotel_db, key, value)

    db.commit()
    db.refresh(hotel_db)
    return {'message': 'Отель өзгөртүлдү'}


@hotel_router.delete('/{hotel_id}/', response_model=dict)
async def delete_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel_db = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel_db:
        raise HTTPException(
            detail='Мындай отель жок',
            status_code=404
        )

    db.delete(hotel_db)
    db.commit()
    return {'message': 'Отель өчүрүлдү'}
