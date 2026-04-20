from django.core.management.base import BaseCommand
from django.utils import timezone
from schedules.models import Booking

class Command(BaseCommand):
    help = 'Обновляет статус прошедших занятий на "completed"'

    def handle(self, *args, **options):
        past_bookings = Booking.objects.filter(
            status='confirmed',
            slot__date__lt=timezone.now().date()
        )
        count = 0
        for booking in past_bookings:
            booking.status = 'completed'
            booking.save()
            count += 1
        self.stdout.write(self.style.SUCCESS(f'Обновлено {count} записей'))