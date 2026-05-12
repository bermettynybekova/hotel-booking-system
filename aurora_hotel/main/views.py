from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.contrib.auth import logout
from .models import Booking, Room
from django.contrib.auth.decorators import login_required
from datetime import datetime, date


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


def booking_site_message(booking):
    room_number = booking.room.room_number or str(booking.room.id)
    floor_digit = str(room_number)[0]
    floor_suffix = 'th'
    if floor_digit == '1':
        floor_suffix = 'st'
    elif floor_digit == '2':
        floor_suffix = 'nd'
    elif floor_digit == '3':
        floor_suffix = 'rd'
    floor_text = f"{floor_digit}{floor_suffix} floor"
    stay_nights = (booking.check_out - booking.check_in).days
    breakfast_fee = 0
    if booking.number_of_guests == 2:
        breakfast_fee = 15
    elif booking.number_of_guests == 3:
        breakfast_fee = 30
    total_cost = booking.room.price * stay_nights + breakfast_fee
    return (
        f"Your room {room_number} is confirmed and located on the {floor_text} of our hotel. "
        f"The {booking.room.get_type_display()} room for {stay_nights} nights for {booking.number_of_guests} {'person' if booking.number_of_guests == 1 else 'people'} costs ${total_cost}. "
        f"See you on {booking.check_in.strftime('%d %B')}!"
    )

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user)
    for booking in bookings:
        booking.site_message = booking_site_message(booking) if booking.status == 'confirmed' else ''
    return render(request, 'my_bookings.html', {'bookings': bookings})


@login_required
def cancel_my_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if booking.status != 'cancelled':
        booking.status = 'cancelled'
        booking.cancelled_by_user = True
        booking.save()
        room = booking.room
        if room and not Booking.objects.filter(room=room, status='confirmed').exists():
            room.is_available = True
            room.save()
        messages.success(request, 'Your booking has been cancelled.')
    else:
        messages.info(request, 'This booking is already cancelled.')
    return redirect('my_bookings')


# ROOMS

def rooms(request):
    check_in = request.GET.get('check_in', '')
    check_out = request.GET.get('check_out', '')
    guests = request.GET.get('guests', '')
    room_type = request.GET.get('room_type', '')
    show_rooms = False
    rooms = []
    error_message = ''

    if check_in and check_out:
        try:
            check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
            check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        except ValueError:
            error_message = 'Введите корректные даты.'
        else:
            if check_in_date >= check_out_date:
                error_message = 'Дата выезда должна быть позже даты заезда.'
            elif check_in_date < date.today():
                error_message = 'Дата заезда не может быть в прошлом.'
            else:
                show_rooms = True
                available_rooms = Room.objects.filter(is_available=True)

                if guests.isdigit():
                    available_rooms = available_rooms.filter(max_capacity__gte=int(guests))

                if room_type in ['standard', 'deluxe', 'suite', 'family', 'economy']:
                    available_rooms = available_rooms.filter(type=room_type)

                busy_room_ids = Booking.objects.filter(
                    status='confirmed',
                    check_in__lt=check_out_date,
                    check_out__gt=check_in_date,
                ).values_list('room_id', flat=True)

                rooms = available_rooms.exclude(id__in=busy_room_ids).order_by('room_number')

    return render(request, 'rooms.html', {
        'rooms': rooms,
        'check_in': check_in,
        'check_out': check_out,
        'guests': guests,
        'room_type': room_type,
        'show_rooms': show_rooms,
        'error_message': error_message,
        'today': date.today().isoformat(),
    })


@login_required(login_url='login')
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id, is_available=True)
    check_in = request.GET.get('check_in', request.POST.get('check_in', ''))
    check_out = request.GET.get('check_out', request.POST.get('check_out', ''))
    guests = request.GET.get('guests', request.POST.get('guests', ''))
    error_message = ''

    if request.method == 'POST':
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        guests = request.POST.get('guests', '1')

        try:
            check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
            check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
            number_of_guests = int(guests) if guests else 1
        except ValueError:
            error_message = 'Введите корректные даты.'
        else:
            if check_in_date >= check_out_date:
                error_message = 'Дата выезда должна быть позже даты заезда.'
            elif check_in_date < date.today():
                error_message = 'Дата заезда не может быть в прошлом.'
            else:
                conflicting = Booking.objects.filter(
                    room=room,
                    status__in=['pending', 'confirmed'],
                    check_in__lt=check_out_date,
                    check_out__gt=check_in_date,
                ).exists()
                if conflicting:
                    error_message = 'Этот номер уже забронирован на выбранные даты.'
                else:
                    Booking.objects.create(
                        user=request.user,
                        room=room,
                        check_in=check_in_date,
                        check_out=check_out_date,
                        number_of_guests=number_of_guests,
                        status='pending'
                    )
                    messages.success(request, 'Номер успешно забронирован. Ожидает подтверждения администратора.')
                    return redirect('my_bookings')

    return render(request, 'book_room.html', {
        'room': room,
        'check_in': check_in,
        'check_out': check_out,
        'guests': guests,
        'error_message': error_message,
        'today': date.today().isoformat(),
    })


# PAGES
def home(request):
    return render(request, 'home.html')

def about(request):
    return render(request, 'about.html')

def offers(request):
    return render(request, 'offers.html')

def services(request):
    services = [
        {
            "name": "Transfer",
            "desc": "Comfortable airport transfer service 24/7",
            "icon": "🚖"
        },
        {
            "name": "Reception",
            "desc": "Call us anytime for help or booking",
            "icon": "📞",
            "phone": "+996551234567"
        },
        {
            "name": "Fitness Hall",
            "desc": "Modern gym equipment for training",
            "icon": "🏋️"
        },
        {
            "name": "Swimming Pool",
            "desc": "Relax in our indoor pool",
            "icon": "🏊"
        },
        {
            "name": "Spa",
            "desc": "Relaxing spa treatments",
            "icon": "💆"
        },
        {
            "name": "Massage",
            "desc": "Professional massage services",
            "icon": "💆‍♀️"
        },
    ]

    return render(request, 'services.html', {'services': services})
def restaurant(request):
    return render(request, 'restaurant.html')

def vacancy(request):
    return render(request, 'vacancy.html')

def contacts(request):
    return render(request, 'contacts.html')


# LOGIN
class UserLoginView(LoginView):
    template_name = 'login.html'

    def get_success_url(self):
        return '/'


# REGISTER
def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data.get('email')
            user.save()
            messages.success(request, "Вы успешно зарегистрировались! Теперь войдите.")
            return redirect('login')
        else:
            messages.error(request, "Ошибка регистрации. Проверьте данные.")
    else:
        form = CustomUserCreationForm()

    return render(request, 'register.html', {'form': form})


# LOGOUT
def user_logout(request):
    logout(request)
    return redirect('home')
