from django.core.management.base import BaseCommand
from main.models import Room


class Command(BaseCommand):
    help = 'Populate the database with 40 hotel rooms'

    def handle(self, *args, **options):
        # Clear existing rooms
        Room.objects.all().delete()

        # Standard Rooms - 10 rooms
        standard_rooms = [
            {'number': '102', 'capacity': 3, 'max_capacity': 3, 'price': 140},
            {'number': '103', 'capacity': 3, 'max_capacity': 3, 'price': 140},
            {'number': '104', 'capacity': 3, 'max_capacity': 3, 'price': 140},
            {'number': '201', 'capacity': 3, 'max_capacity': 3, 'price': 140},
            {'number': '202', 'capacity': 3, 'max_capacity': 3, 'price': 140},
            {'number': '402', 'capacity': 2, 'max_capacity': 2, 'price': 140},
            {'number': '305', 'capacity': 2, 'max_capacity': 2, 'price': 140},
            {'number': '306', 'capacity': 2, 'max_capacity': 2, 'price': 140},
            {'number': '302', 'capacity': 2, 'max_capacity': 2, 'price': 140},
            {'number': '401', 'capacity': 2, 'max_capacity': 2, 'price': 140},
        ]

        for room in standard_rooms:
            Room.objects.create(
                room_number=room['number'],
                name=f"Standard Room {room['number']}",
                type='standard',
                capacity=room['capacity'],
                max_capacity=room['max_capacity'],
                price=room['price'],
                is_available=True
            )

        # Deluxe Rooms - 9 rooms
        deluxe_rooms = [
            {'number': '105', 'capacity': 2, 'max_capacity': 2, 'price': 170},
            {'number': '106', 'capacity': 2, 'max_capacity': 2, 'price': 170},
            {'number': '206', 'capacity': 2, 'max_capacity': 2, 'price': 170},
            {'number': '404', 'capacity': 2, 'max_capacity': 2, 'price': 170},
            {'number': '405', 'capacity': 2, 'max_capacity': 2, 'price': 170},
            {'number': '701', 'capacity': 3, 'max_capacity': 3, 'price': 170},
            {'number': '702', 'capacity': 3, 'max_capacity': 3, 'price': 170},
            {'number': '703', 'capacity': 3, 'max_capacity': 3, 'price': 170},
            {'number': '704', 'capacity': 3, 'max_capacity': 3, 'price': 170},
        ]

        for room in deluxe_rooms:
            Room.objects.create(
                room_number=room['number'],
                name=f"Deluxe Room {room['number']}",
                type='deluxe',
                capacity=room['capacity'],
                max_capacity=room['max_capacity'],
                price=room['price'],
                is_available=True
            )

        # Suite Rooms - 8 rooms
        suite_rooms = [
            {'number': '406', 'capacity': 3, 'max_capacity': 3, 'price': 200},
            {'number': '501', 'capacity': 3, 'max_capacity': 3, 'price': 200},
            {'number': '502', 'capacity': 3, 'max_capacity': 3, 'price': 200},
            {'number': '503', 'capacity': 3, 'max_capacity': 3, 'price': 200},
            {'number': '504', 'capacity': 2, 'max_capacity': 2, 'price': 200},
            {'number': '505', 'capacity': 2, 'max_capacity': 2, 'price': 200},
            {'number': '605', 'capacity': 2, 'max_capacity': 2, 'price': 200},
            {'number': '606', 'capacity': 2, 'max_capacity': 2, 'price': 200},
        ]

        for room in suite_rooms:
            Room.objects.create(
                room_number=room['number'],
                name=f"Suite Room {room['number']}",
                type='suite',
                capacity=room['capacity'],
                max_capacity=room['max_capacity'],
                price=room['price'],
                is_available=True
            )

        # Economy Rooms - 8 rooms
        economy_rooms = [
            {'number': '101', 'capacity': 2, 'max_capacity': 2, 'price': 80},
            {'number': '203', 'capacity': 3, 'max_capacity': 3, 'price': 80},
            {'number': '204', 'capacity': 3, 'max_capacity': 3, 'price': 80},
            {'number': '205', 'capacity': 3, 'max_capacity': 3, 'price': 80},
            {'number': '301', 'capacity': 3, 'max_capacity': 3, 'price': 80},
            {'number': '303', 'capacity': 3, 'max_capacity': 3, 'price': 80},
            {'number': '603', 'capacity': 2, 'max_capacity': 2, 'price': 80},
            {'number': '604', 'capacity': 2, 'max_capacity': 2, 'price': 80},
        ]

        for room in economy_rooms:
            Room.objects.create(
                room_number=room['number'],
                name=f"Economy Room {room['number']}",
                type='economy',
                capacity=room['capacity'],
                max_capacity=room['max_capacity'],
                price=room['price'],
                is_available=True
            )

        # Family Rooms - 5 rooms
        family_rooms = [
            {'number': '304', 'capacity': 2, 'max_capacity': 4, 'price': 150},
            {'number': '403', 'capacity': 2, 'max_capacity': 4, 'price': 150},
            {'number': '506', 'capacity': 2, 'max_capacity': 4, 'price': 150},
            {'number': '601', 'capacity': 2, 'max_capacity': 4, 'price': 150},
            {'number': '602', 'capacity': 2, 'max_capacity': 5, 'price': 150},
        ]

        for room in family_rooms:
            Room.objects.create(
                room_number=room['number'],
                name=f"Family Room {room['number']}",
                type='family',
                capacity=room['capacity'],
                max_capacity=room['max_capacity'],
                price=room['price'],
                is_available=True
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created 40 rooms:'
                f'\n  10 Standard Rooms'
                f'\n  9 Deluxe Rooms'
                f'\n  8 Suite Rooms'
                f'\n  8 Economy Rooms'
                f'\n  5 Family Rooms'
            )
        )
