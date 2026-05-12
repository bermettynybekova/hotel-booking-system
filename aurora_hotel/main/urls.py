from django.urls import path
from . import views
from .views import UserLoginView, register
from . import admin_views

urlpatterns = [
    path('', views.home, name='home'),

    path('about/', views.about, name='about'),
    path('rooms/', views.rooms, name='rooms'),
    path('offers/', views.offers, name='offers'),
    path('services/', views.services, name='services'),
    path('restaurant/', views.restaurant, name='restaurant'),
    path('vacancy/', views.vacancy, name='vacancy'),
    path('contacts/', views.contacts, name='contacts'),
    path('dashboard/', admin_views.dashboard, name='dashboard'),
    path('dashboard/rooms/', admin_views.rooms_management, name='rooms_management'),
    path('dashboard/room/<int:room_id>/', admin_views.room_detail, name='room_detail'),
    path('dashboard/room/<int:room_id>/delete/', admin_views.delete_room, name='delete_room'),
    path('dashboard/confirm/<int:booking_id>/', admin_views.confirm_booking, name='confirm_booking'),
    path('dashboard/cancel/<int:booking_id>/', admin_views.cancel_booking, name='cancel_booking'),
    path('dashboard/bookings/', admin_views.booking_archive, name='booking_archive'),

    # USER BOOKING ACTIONS
    path('my-bookings/cancel/<int:booking_id>/', views.cancel_my_booking, name='cancel_my_booking'),

    # AUTH
    path('register/', register, name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', views.user_logout, name='logout'),

    # ✅ BOOKING FIXED
    path('book/<int:room_id>/', views.book_room, name='book_room'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
]