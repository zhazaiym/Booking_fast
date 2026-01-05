from .db import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Enum, Date, ForeignKey, Text, SmallInteger, DateTime, Table, Column
from typing import Optional, List
from enum import Enum as PyEnum
from datetime import date, datetime


class RoleChoices(str, PyEnum):
    client = 'client'
    owner = 'owner'


class RoomTypeChoices(str, PyEnum):
    luxury = 'Люкс'
    semi_luxury = 'Полулюкс'
    family = 'Семеный'
    economy = 'Эконом'
    single = 'Одноместный'


class RoomStatusChoices(str, PyEnum):
    occupied = 'Занят'
    booked = 'Забронирован'
    available = 'Свободен'



class Country(Base):
    __tablename__ = 'countries'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    country_image: Mapped[str] = mapped_column(String)
    country_name: Mapped[str] = mapped_column(String(40), unique=True)

    cities: Mapped[List['City']] = relationship('City', back_populates='country',
                                                cascade='all, delete-orphan')
    hotels: Mapped[List['Hotel']] = relationship('Hotel', back_populates='country',
                                                 cascade='all, delete-orphan')
    users: Mapped[List['UserProfile']] = relationship('UserProfile', back_populates='country',
                                                      cascade='all, delete-orphan')

    def __repr__(self):
        return f'{self.country_name}'


class UserProfile(Base):
    __tablename__ = 'user_profiles'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(30))
    last_name: Mapped[str] = mapped_column(String(50))
    username: Mapped[str] = mapped_column(String)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    user_image: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    country_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('countries.id'), nullable=True)
    country: Mapped[Optional['Country']] = relationship('Country', back_populates='users')

    password: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    role: Mapped[RoleChoices] = mapped_column(Enum(RoleChoices), default=RoleChoices.client)
    created_date: Mapped[date] = mapped_column(Date, default=date.today)

    bookings: Mapped[List['Booking']] = relationship('Booking', back_populates='user', cascade='all, delete-orphan')
    hotels:Mapped[List['Hotel']] = relationship('Hotel', back_populates='owner')
    reviews: Mapped[List['Review']] = relationship('Review', back_populates='user', cascade='all, delete-orphan')

    user_token: Mapped[List['RefreshToken']] = relationship(back_populates='token_user',
                                                            cascade='all, delete-orphan')

    def __str__(self):
        return f'{self.first_name},  {self.last_name}'


class RefreshToken(Base):
    __tablename__ = 'refresh_token'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user_profiles.id'))
    token_user: Mapped[UserProfile] = relationship(UserProfile, back_populates='user_token')
    token: Mapped[str] = mapped_column(String)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow())



class City(Base):

    __tablename__ = 'cities'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    city_name: Mapped[str] = mapped_column(String(100))
    city_image: Mapped[str] = mapped_column(String(255))
    country_id: Mapped[Optional[int]] = mapped_column(ForeignKey('countries.id'), nullable=True)

    country: Mapped[Optional['Country']] = relationship(back_populates='cities')
    hotels: Mapped[List['Hotel']] = relationship(back_populates='city',
                                                 cascade='all, delete-orphan')

    def __repr__(self):
        return f'{self.city_name}'


class Service(Base):
    __tablename__ = 'services'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    service_image: Mapped[str] = mapped_column(String(255))
    service_name: Mapped[str] = mapped_column(String(50))


    def __repr__(self):
        return f'{self.service_name}'


class Hotel(Base):
    __tablename__ = 'hotels'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_name: Mapped[str] = mapped_column(String(50))
    street: Mapped[str] = mapped_column(String(100))
    postal_code: Mapped[int] = mapped_column(Integer)
    hotel_stars: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Text)
    country_id: Mapped[int] = mapped_column(ForeignKey('countries.id'))
    city_id: Mapped[int] = mapped_column(ForeignKey('cities.id'))
    owner_id: Mapped[Optional[int]] = mapped_column(ForeignKey('user_profiles.id'), nullable=True)

    country: Mapped['Country'] = relationship(back_populates='hotels')
    city: Mapped['City'] = relationship(back_populates='hotels')
    owner: Mapped[UserProfile] = relationship(UserProfile, back_populates='hotels')

    hotel_images: Mapped[List['HotelImage']] = relationship(back_populates='hotel',
                                                            cascade='all, delete-orphan')
    hotel_rooms: Mapped[List['Room']] = relationship(back_populates='hotel',
                                                     cascade='all, delete-orphan')
    hotel_reviews: Mapped[List['Review']] = relationship(back_populates='hotel',
                                                         cascade='all, delete-orphan')
    bookings: Mapped[List['Booking']] = relationship(back_populates='hotel',
                                                     cascade='all, delete-orphan')

    def __repr__(self):
        return f'{self.hotel_name}'


class HotelImage(Base):
    __tablename__ = 'hotel_images'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_image: Mapped[str] = mapped_column(String(255))
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotels.id'))

    hotel: Mapped['Hotel'] = relationship(back_populates='hotel_images')

    def __repr__(self):
        return f'{self.hotel}, {self.hotel_image}'


class Room(Base):
    __tablename__ = 'rooms'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room_number: Mapped[int] = mapped_column(SmallInteger)
    price: Mapped[int] = mapped_column(SmallInteger)
    room_type: Mapped[RoomTypeChoices] = mapped_column(Enum(RoomTypeChoices))
    room_status: Mapped[RoomStatusChoices] = mapped_column(Enum(RoomStatusChoices))
    description: Mapped[str] = mapped_column(Text)
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotels.id'))

    hotel: Mapped['Hotel'] = relationship(back_populates='hotel_rooms')
    room_photos: Mapped[List['RoomImage']] = relationship(back_populates='room',
                                                          cascade='all, delete-orphan')
    bookings: Mapped[List['Booking']] = relationship(back_populates='room',
                                                     cascade='all, delete-orphan')

    def __repr__(self):
        return f'{self.hotel}, {self.room_number}'


class RoomImage(Base):
    __tablename__ = 'room_images'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room_image: Mapped[str] = mapped_column(String(255))
    room_id: Mapped[int] = mapped_column(ForeignKey('rooms.id'))

    room: Mapped['Room'] = relationship(back_populates='room_photos')

    def __repr__(self):
        return f'{self.room}, {self.room_image}'


class Review(Base):
    __tablename__ = 'reviews'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user_profiles.id'))
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotels.id'))
    rating: Mapped[int] = mapped_column(SmallInteger)
    comment: Mapped[str] = mapped_column(Text)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped['UserProfile'] = relationship(back_populates='reviews')
    hotel: Mapped['Hotel'] = relationship(back_populates='hotel_reviews')

    def __repr__(self):
        return f'{self.user}, {self.hotel}'


class Booking(Base):
    __tablename__ = 'bookings'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user_profiles.id'))
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotels.id'))
    room_id: Mapped[int] = mapped_column(ForeignKey('rooms.id'))
    check_in: Mapped[date] = mapped_column(Date)
    check_out: Mapped[date] = mapped_column(Date)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[UserProfile] = relationship(UserProfile, back_populates='bookings')
    hotel: Mapped[Hotel] = relationship(Hotel, back_populates='bookings')
    room: Mapped[Room] = relationship(Room, back_populates='bookings')

    def __repr__(self):
        return f'{self.user}, {self.hotel}, {self.room}'