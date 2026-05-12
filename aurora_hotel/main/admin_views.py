from django.conf import settings
from django.core.mail import send_mail
from django.db.models import Count
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from datetime import datetime, timedelta
from .models import Room, Booking


@staff_member_required
def dashboard(request):
    # Room statistics
    total_rooms = Room.objects.count()
    standard_rooms = Room.objects.filter(type='standard')
    deluxe_rooms = Room.objects.filter(type='deluxe')
    suite_rooms = Room.objects.filter(type='suite')
    economy_rooms = Room.objects.filter(type='economy')
    family_rooms = Room.objects.filter(type='family')

    # Booking statistics
    total_bookings = Booking.objects.count()
    pending_bookings = Booking.objects.filter(status='pending')
    confirmed_bookings = Booking.objects.filter(status='confirmed')
    cancelled_bookings = Booking.objects.filter(status='cancelled')
    user_cancelled_bookings = Booking.objects.filter(status='cancelled', cancelled_by_user=True)

    # Calculate income from confirmed bookings
    total_income = 0
    for booking in confirmed_bookings:
        if booking.room:
            days = (booking.check_out - booking.check_in).days
            total_income += booking.room.price * days

    # Occupancy - count by is_available field
    available_rooms_count = Room.objects.filter(is_available=True).count()
    occupied_rooms_count = Room.objects.filter(is_available=False).count()

    context = {
        'total_rooms': total_rooms,
        'total_bookings': total_bookings,
        'total_income': total_income,
        'pending_bookings': pending_bookings,
        'confirmed_bookings': confirmed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'user_cancelled_bookings': user_cancelled_bookings,
        'occupied_rooms': occupied_rooms_count,
        'available_rooms': available_rooms_count,
        'standard_rooms': standard_rooms,
        'deluxe_rooms': deluxe_rooms,
        'suite_rooms': suite_rooms,
        'economy_rooms': economy_rooms,
        'family_rooms': family_rooms,
    }

    return render(request, 'admin_dashboard.html', context)


@staff_member_required
def rooms_management(request):
    """Manage all rooms in the hotel"""
    rooms_by_type = {
        'standard': Room.objects.filter(type='standard').order_by('room_number'),
        'deluxe': Room.objects.filter(type='deluxe').order_by('room_number'),
        'suite': Room.objects.filter(type='suite').order_by('room_number'),
        'economy': Room.objects.filter(type='economy').order_by('room_number'),
        'family': Room.objects.filter(type='family').order_by('room_number'),
    }

    context = {
        'rooms_by_type': rooms_by_type,
    }
    return render(request, 'admin_rooms.html', context)


@staff_member_required
def room_detail(request, room_id):
    """View room details and bookings"""
    room = get_object_or_404(Room, id=room_id)
    bookings = Booking.objects.filter(room=room).order_by('-created_at')

    context = {
        'room': room,
        'bookings': bookings,
    }
    return render(request, 'admin_room_detail.html', context)


@staff_member_required
def booking_archive(request):
    status = request.GET.get('status', '').lower()
    if status == 'waiting':
        status = 'pending'

    bookings = Booking.objects.all().order_by('-created_at')
    if status in ['pending', 'confirmed', 'cancelled']:
        bookings = bookings.filter(status=status)

    status_counts = {
        'pending': Booking.objects.filter(status='pending').count(),
        'confirmed': Booking.objects.filter(status='confirmed').count(),
        'cancelled': Booking.objects.filter(status='cancelled').count(),
    }

    context = {
        'bookings': bookings,
        'selected_status': status,
        'status_counts': status_counts,
    }
    return render(request, 'admin_booking_archive.html', context)


@staff_member_required
def delete_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if room.type == 'deluxe':
        messages.error(request, ' Deluxe rooms cannot be deleted here.')
    else:
        room.delete()
        messages.success(request, f'Room {room.room_number} deleted successfully.')
    return redirect('rooms_management')


def get_floor_from_room_number(room_number):
    room_number = str(room_number or '')
    if room_number and room_number[0].isdigit():
        digit = int(room_number[0])
        suffix = 'th'
        if digit == 1:
            suffix = 'st'
        elif digit == 2:
            suffix = 'nd'
        elif digit == 3:
            suffix = 'rd'
        return f"{digit}{suffix} floor"
    return 'unknown floor'


@staff_member_required
def confirm_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    room = booking.room
    booking.status = 'confirmed'
    booking.save()

    if room:
        room.is_available = False
        room.save()

    if booking.user and booking.user.email:
        room_number = room.room_number or str(room.id)
        stay_nights = (booking.check_out - booking.check_in).days
        room_floor = get_floor_from_room_number(room_number)
        breakfast_fee = 0
        if booking.number_of_guests == 2:
            breakfast_fee = 15
        elif booking.number_of_guests == 3:
            breakfast_fee = 30
        total_cost = room.price * stay_nights + breakfast_fee
        check_in_date = booking.check_in.strftime('%d %B')
        num_guests = booking.number_of_guests

        subject = 'Ваше бронирование подтверждено - Aurora Hotel'
        message = (
            f"Здравствуйте, {booking.user.username}!\n\n"
            f"Your room {room_number} is confirmed and located on the {room_floor} of our hotel.\n"
            f"The {room.get_type_display()} room for {stay_nights} nights for {num_guests} {'person' if num_guests == 1 else 'people'} costs ${total_cost}.\n"
            f"See you on {check_in_date}!\n\n"
            "Best regards,\nAurora Hotel"
        )
        send_mail(
            subject,
            message,
            getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@aurorahotel.com'),
            [booking.user.email],
            fail_silently=False,
        )

    messages.success(request, f'Booking for {booking.user.username} confirmed!')
    return redirect('dashboard')


@staff_member_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    room = booking.room
    booking.status = 'cancelled'
    booking.cancelled_by_user = False
    booking.save()

    if room and not Booking.objects.filter(room=room, status='confirmed').exists():
        room.is_available = True
        room.save()

    messages.success(request, f'Booking for {booking.user.username} cancelled.')
    return redirect('dashboard')
