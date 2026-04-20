from django.contrib import admin
from django import forms
from django.utils.safestring import mark_safe
from django.utils import timezone
from datetime import timedelta
from .models import ScheduleSlot, Booking


class ScheduleSlotForm(forms.ModelForm):
    class Meta:
        model = ScheduleSlot
        fields = '__all__'
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'location': forms.TextInput(attrs={'style': 'width: 400px;'}),
            'teacher': forms.TextInput(attrs={
                'style': 'width: 250px;',
                'placeholder': 'Имя для отображения (если нет аккаунта)',
            }),
        }

    def clean(self):
        cleaned = super().clean()
        teacher_user = cleaned.get('teacher_user')
        if teacher_user and not cleaned.get('teacher'):
            cleaned['teacher'] = teacher_user.full_name or teacher_user.username
        return cleaned


@admin.register(ScheduleSlot)
class ScheduleSlotAdmin(admin.ModelAdmin):
    form = ScheduleSlotForm
    list_display = (
        'course',
        'date',
        'start_time',
        'end_time',
        'teacher_display',
        'free_places_display',
        'status',
        'current_students',
        'max_students',
    )
    list_filter = ('course', 'status', 'date', 'teacher_user')
    search_fields = (
        'course__title', 'teacher', 'location',
        'teacher_user__full_name', 'teacher_user__email',
    )
    list_editable = ('status',)
    date_hierarchy = 'date'
    actions = ['create_month_schedule', 'mark_as_available', 'mark_as_booked']
    autocomplete_fields = ('teacher_user',)

    fieldsets = (
        ('Курс', {'fields': ('course',)}),
        ('Дата и время', {'fields': ('date', 'start_time', 'end_time')}),
        ('Место и преподаватель', {
            'fields': ('location', 'teacher_user', 'teacher'),
            'description': '`teacher_user` — выбор из зарегистрированных '
                           'преподавателей (получат доступ в свой ЛК). '
                           'Поле `teacher` — текстовое отображение, '
                           'заполнится автоматически.',
        }),
        ('Вместимость', {'fields': ('max_students', 'current_students')}),
        ('Статус', {'fields': ('status',)}),
    )
    readonly_fields = ('current_students',)

    @admin.display(description='Преподаватель', ordering='teacher_user__full_name')
    def teacher_display(self, obj):
        if obj.teacher_user_id:
            return obj.teacher_user.full_name or obj.teacher_user.email
        return obj.teacher or '—'

    def free_places_display(self, obj):
        free = obj.max_students - obj.current_students
        if obj.status == 'available' and free > 0:
            return mark_safe(f'<span style="color: #28a745;">✅ {free} мест</span>')
        elif obj.status == 'booked':
            return mark_safe('<span style="color: #ff9800;">🔴 Занято</span>')
        return mark_safe('<span style="color: #999;">⏸️ Недоступно</span>')
    free_places_display.short_description = 'Свободно'

    def create_month_schedule(self, request, queryset):
        schedule_template = [
            (0, '10:00', '12:00', 'Анна Иванова'),
            (0, '14:00', '16:00', 'Анна Иванова'),
            (1, '10:00', '12:00', 'Елена Крылова'),
            (2, '10:00', '12:00', 'Мария Соколова'),
            (2, '14:00', '16:00', 'Мария Соколова'),
            (3, '10:00', '12:00', 'Анна Иванова'),
            (4, '10:00', '12:00', 'Елена Крылова'),
            (4, '14:00', '16:00', 'Елена Крылова'),
            (5, '11:00', '13:00', 'Анна Иванова'),
        ]
        start_date = timezone.now().date()
        end_date = start_date + timedelta(days=30)
        created_count = 0
        for course in queryset:
            current_date = start_date
            while current_date <= end_date:
                weekday = current_date.weekday()
                for template in schedule_template:
                    if template[0] == weekday:
                        slot, created = ScheduleSlot.objects.get_or_create(
                            course=course,
                            date=current_date,
                            start_time=template[1],
                            defaults={
                                'end_time': template[2],
                                'teacher': template[3],
                                'max_students': 10,
                                'status': 'available'
                            }
                        )
                        if created:
                            created_count += 1
                current_date += timedelta(days=1)
        self.message_user(request, f'✅ Создано {created_count} новых слотов для {queryset.count()} курсов')
    create_month_schedule.short_description = '📅 Создать расписание на месяц для выбранных курсов'

    def mark_as_available(self, request, queryset):
        updated = queryset.update(status='available')
        self.message_user(request, f'✅ {updated} слотов отмечено как доступные')
    mark_as_available.short_description = '🔓 Отметить как доступные'

    def mark_as_booked(self, request, queryset):
        updated = queryset.update(status='booked')
        self.message_user(request, f'🔒 {updated} слотов отмечено как занятые')
    mark_as_booked.short_description = '🔒 Отметить как занятые'


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'course_display', 'slot_display', 'status', 'booking_date')
    list_filter = ('status', 'slot__course', 'slot__date')
    search_fields = ('user__email', 'slot__course__title')
    list_editable = ('status',)

    def course_display(self, obj):
        return obj.slot.course.title
    course_display.short_description = 'Курс'

    def slot_display(self, obj):
        return obj.slot.display_datetime
    slot_display.short_description = 'Дата и время'