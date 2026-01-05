from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.models import HotelImage, Hotel
from mysite.database.schema import HotelImageInputSchema, HotelImageOutSchema
from mysite.database.db import SessionLocal

hotel_image_router = APIRouter(prefix='/hotel_images', tags=['HotelImage CRUD'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@hotel_image_router.get('/', response_model=List[HotelImageOutSchema])
async def list_hotel_image(db: Session = Depends(get_db)):
    return db.query(HotelImage).all()


@hotel_image_router.get('/{hotel_image_id}/', response_model=HotelImageOutSchema)
async def detail_hotel_image(hotel_image_id: int, db: Session = Depends(get_db)):
    hotel_image_db = db.query(HotelImage).filter(HotelImage.id == hotel_image_id).first()
    if not hotel_image_db:
        raise HTTPException(detail='Мындай сүрөт жок', status_code=404)
    return hotel_image_db


@hotel_image_router.post('/', response_model=HotelImageOutSchema)
async def create_hotel_image(hotel_image: HotelImageInputSchema, db: Session = Depends(get_db)):
    existing_hotel = db.query(Hotel).filter(
        Hotel.id == hotel_image.hotel_id
    ).first()
    if not existing_hotel:
        raise HTTPException(
            detail='Мындай отель жок',
            status_code=404
        )

    hotel_image_db = HotelImage(**hotel_image.dict())
    db.add(hotel_image_db)
    db.commit()
    db.refresh(hotel_image_db)
    return hotel_image_db


@hotel_image_router.put('/{hotel_image_id}/', response_model=dict)
async def update_hotel_image(
        hotel_image_id: int,
        hotel_image: HotelImageInputSchema,
        db: Session = Depends(get_db)
):
    hotel_image_db = db.query(HotelImage).filter(HotelImage.id == hotel_image_id).first()
    if not hotel_image_db:
        raise HTTPException(status_code=404, detail='Мындай сүрөт жок')

    for key, value in hotel_image.dict().items():
        setattr(hotel_image_db, key, value)

    db.commit()
    db.refresh(hotel_image_db)
    return {'message': 'Отелдин сүрөтү өзгөртүлдү'}


@hotel_image_router.delete('/{hotel_image_id}/', response_model=dict)
async def delete_hotel_image(hotel_image_id: int, db: Session = Depends(get_db)):
    hotel_image_db = db.query(HotelImage).filter(HotelImage.id == hotel_image_id).first()
    if not hotel_image_db:
        raise HTTPException(
            detail='Мындай сүрөт жок',
            status_code=404
        )

    db.delete(hotel_image_db)
    db.commit()
    return {'message': 'Отелдин сүрөтү өчүрүлдү'}
