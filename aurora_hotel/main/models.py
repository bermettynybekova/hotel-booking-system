from django.db import models
from django.contrib.auth.models import User


class Room(models.Model):
    TYPE_CHOICES = [
        ('standard', 'Standard'),
        ('deluxe', 'Deluxe'),
        ('suite', 'Suite'),
        ('economy', 'Economy'),
        ('family', 'Family'),
    ]

    room_number = models.CharField(max_length=10, null=True, blank=True)
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    capacity = models.IntegerField(default=2)
    max_capacity = models.IntegerField(default=2)
    price = models.IntegerField()
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Room {self.room_number} ({self.get_type_display()})"

    @property
    def capacity_display(self):
        if self.max_capacity and self.max_capacity != self.capacity:
            return f"{self.capacity}-{self.max_capacity} people"
        return f"{self.capacity} people"

    @property
    def features(self):
        features_map = {
            'standard': ['Breakfast', 'Wi-Fi', '24/7 Reception'],
            'deluxe': ['Breakfast', 'Spa', 'Fitness hall', 'Pool', 'Massage'],
            'suite': ['Breakfast', 'Spa', 'Fitness hall', 'Pool', 'Massage'],
            'economy': ['Breakfast', 'Wi-Fi', 'City view'],
            'family': ['Breakfast', 'Family space', 'Kids under 12 free breakfast'],
        }
        return features_map.get(self.type, [])

    @property
    def price_note(self):
        if self.type == 'family':
            return 'Family rate – up to 4 people, kids under 12 stay with free breakfast'
        return 'Breakfast +$15 for 2 people, +$30 for 3 people'

    class Meta:
        ordering = ['room_number']


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, null=True, blank=True)

    check_in = models.DateField()
    check_out = models.DateField()
    number_of_guests = models.IntegerField(default=1)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    cancelled_by_user = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.room}"