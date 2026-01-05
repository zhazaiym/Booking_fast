from sqladmin import ModelView
from mysite.database.models import (
    Country, UserProfile, RefreshToken, City, Service,
    Hotel, HotelImage, Room, RoomImage, Review, Booking
)


class CountryAdmin(ModelView, model=Country):
    column_list = [Country.id, Country.country_name, Country.country_image]

class UserProfileAdmin(ModelView, model=UserProfile):
    column_list = [
        UserProfile.id,
        UserProfile.username,
        UserProfile.first_name,
        UserProfile.last_name,
        UserProfile.email,
        UserProfile.role,
        UserProfile.created_date
    ]

class RefreshTokenAdmin(ModelView, model=RefreshToken):
     column_list = [RefreshToken.id, RefreshToken.user_id, RefreshToken.token, RefreshToken.created_date]


class CityAdmin(ModelView, model=City):
    column_list = [City.id, City.city_name, City.country, City.city_image]


class ServiceAdmin(ModelView, model=Service):
    column_list = [Service.id, Service.service_name, Service.service_image]

class HotelAdmin(ModelView, model=Hotel):
    column_list = [
        Hotel.id,
        Hotel.hotel_name,
        Hotel.hotel_stars,
        Hotel.city,
        Hotel.country,
        Hotel.owner
    ]


class HotelImageAdmin(ModelView, model=HotelImage):

    column_list = [HotelImage.id, HotelImage.hotel, HotelImage.hotel_image]


class RoomAdmin(ModelView, model=Room):
    column_list = [
        Room.id,
        Room.hotel,
        Room.room_number,
        Room.room_type,
        Room.room_status,
        Room.price
    ]


class RoomImageAdmin(ModelView, model=RoomImage):
    column_list = [RoomImage.id, RoomImage.room, RoomImage.room_image]
    column_sortable_list = [RoomImage.id]


class ReviewAdmin(ModelView, model=Review):
    column_list = [
        Review.id,
        Review.user,
        Review.hotel,
        Review.rating,
        Review.comment,
        Review.created_date
    ]


class BookingAdmin(ModelView, model=Booking):
    column_list = [
        Booking.id,
        Booking.user,
        Booking.hotel,
        Booking.room,
        Booking.check_in,
        Booking.check_out,
        Booking.created_date
    ]
