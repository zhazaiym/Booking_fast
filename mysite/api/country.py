from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.models import Country
from mysite.database.schema import CountryInputSchema, CountryOutSchema
from mysite.database.db import SessionLocal

country_router = APIRouter(prefix='/countries', tags=['Country CRUD'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@country_router.get('/', response_model=List[CountryOutSchema])
async def list_country(db: Session = Depends(get_db)):
    return db.query(Country).all()


@country_router.get('/{country_id}/', response_model=CountryOutSchema)
async def detail_country(country_id: int, db: Session = Depends(get_db)):
    country_db = db.query(Country).filter(Country.id == country_id).first()
    if not country_db:
        raise HTTPException(detail='Мындай өлкө жок', status_code=404)
    return country_db


@country_router.post('/', response_model=CountryOutSchema)
async def create_country(country: CountryInputSchema, db: Session = Depends(get_db)):
    existing_country = db.query(Country).filter(
        Country.country_name == country.country_name
    ).first()
    if existing_country:
        raise HTTPException(
            detail='Мындай өлкө мурда катталган',
            status_code=400
        )

    country_db = Country(**country.dict())
    db.add(country_db)
    db.commit()
    db.refresh(country_db)
    return country_db


@country_router.put('/{country_id}/', response_model=dict)
async def update_country(
        country_id: int,
        country: CountryInputSchema,
        db: Session = Depends(get_db)
):
    country_db = db.query(Country).filter(Country.id == country_id).first()
    if not country_db:
        raise HTTPException(status_code=404, detail='Мындай өлкө жок')

    for key, value in country.dict().items():
        setattr(country_db, key, value)

    db.commit()
    db.refresh(country_db)
    return {'message': 'Өлкө өзгөртүлдү'}


@country_router.delete('/{country_id}/', response_model=dict)
async def delete_country(country_id: int, db: Session = Depends(get_db)):
    country_db = db.query(Country).filter(Country.id == country_id).first()
    if not country_db:
        raise HTTPException(
            detail='Мындай өлкө жок',
            status_code=404
        )

    db.delete(country_db)
    db.commit()
    return {'message': 'Өлкө өчүрүлдү'}
