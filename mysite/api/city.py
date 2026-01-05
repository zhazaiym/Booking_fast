from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.models import City, Country
from mysite.database.schema import CityInputSchema, CityOutSchema
from mysite.database.db import SessionLocal

city_router = APIRouter(prefix='/cities', tags=['City CRUD'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@city_router.get('/', response_model=List[CityOutSchema])
async def list_city(db: Session = Depends(get_db)):
    return db.query(City).all()


@city_router.get('/{city_id}/', response_model=CityOutSchema)
async def detail_city(city_id: int, db: Session = Depends(get_db)):
    city_db = db.query(City).filter(City.id == city_id).first()
    if not city_db:
        raise HTTPException(detail='Мындай шаар жок', status_code=404)
    return city_db


@city_router.post('/', response_model=CityOutSchema)
async def create_city(city: CityInputSchema, db: Session = Depends(get_db)):
    if city.country_id:
        existing_country = db.query(Country).filter(
            Country.id == city.country_id
        ).first()
        if not existing_country:
            raise HTTPException(
                detail='Мындай өлкө жок',
                status_code=404
            )

    existing_city = db.query(City).filter(
        City.city_name == city.city_name,
        City.country_id == city.country_id
    ).first()
    if existing_city:
        raise HTTPException(
            detail='Бул өлкөдө мындай шаар мурда катталган',
            status_code=400
        )

    city_db = City(**city.dict())
    db.add(city_db)
    db.commit()
    db.refresh(city_db)
    return city_db


@city_router.put('/{city_id}/', response_model=dict)
async def update_city(
        city_id: int,
        city: CityInputSchema,
        db: Session = Depends(get_db)
):
    city_db = db.query(City).filter(City.id == city_id).first()
    if not city_db:
        raise HTTPException(status_code=404, detail='Мындай шаар жок')

    for key, value in city.dict().items():
        setattr(city_db, key, value)

    db.commit()
    db.refresh(city_db)
    return {'message': 'Шаар өзгөртүлдү'}


@city_router.delete('/{city_id}/', response_model=dict)
async def delete_city(city_id: int, db: Session = Depends(get_db)):
    city_db = db.query(City).filter(City.id == city_id).first()
    if not city_db:
        raise HTTPException(
            detail='Мындай шаар жок',
            status_code=404
        )

    db.delete(city_db)
    db.commit()
    return {'message': 'Шаар өчүрүлдү'}
