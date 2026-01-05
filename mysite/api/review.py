from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.models import Review, UserProfile, Hotel
from mysite.database.schema import ReviewInputSchema, ReviewOutSchema
from mysite.database.db import SessionLocal

review_router = APIRouter(prefix='/reviews', tags=['Review CRUD'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@review_router.get('/', response_model=List[ReviewOutSchema])
async def list_review(db: Session = Depends(get_db)):
    return db.query(Review).all()


@review_router.get('/{review_id}/', response_model=ReviewOutSchema)
async def detail_review(review_id: int, db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(detail='Мындай баалоо жок', status_code=404)
    return review_db


@review_router.post('/', response_model=ReviewOutSchema)
async def create_review(review: ReviewInputSchema, db: Session = Depends(get_db)):
    existing_user = db.query(UserProfile).filter(
        UserProfile.id == review.user_id
    ).first()
    if not existing_user:
        raise HTTPException(
            detail='Мындай колдонуучу жок',
            status_code=404
        )

    existing_hotel = db.query(Hotel).filter(
        Hotel.id == review.hotel_id
    ).first()
    if not existing_hotel:
        raise HTTPException(
            detail='Мындай отель жок',
            status_code=404
        )

    if review.rating < 1 or review.rating > 10:
        raise HTTPException(
            detail='Рейтинг 1 менен 10 ортосунда болушу керек',
            status_code=400
        )

    review_db = Review(**review.dict())
    db.add(review_db)
    db.commit()
    db.refresh(review_db)
    return review_db


@review_router.put('/{review_id}/', response_model=dict)
async def update_review(
        review_id: int,
        review: ReviewInputSchema,
        db: Session = Depends(get_db)
):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(status_code=404, detail='Мындай баалоо жок')

    if review.rating < 1 or review.rating > 10:
        raise HTTPException(
            detail='Рейтинг 1 менен 10 ортосунда болушу керек',
            status_code=400
        )

    for key, value in review.dict().items():
        setattr(review_db, key, value)

    db.commit()
    db.refresh(review_db)
    return {'message': 'Баалоо өзгөртүлдү'}


@review_router.delete('/{review_id}/', response_model=dict)
async def delete_review(review_id: int, db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(
            detail='Мындай баалоо жок',
            status_code=404
        )

    db.delete(review_db)
    db.commit()
    return {'message': 'Баалоо өчүрүлдү'}
