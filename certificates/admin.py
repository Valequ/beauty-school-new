from django.contrib import admin
from django.utils.html import format_html

from .models import Certificate


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('number', 'user_display', 'course_display', 'issued_at', 'pdf_link')
    search_fields = ('number', 'user_course__user__email', 'user_course__course__title')
    readonly_fields = ('number', 'issued_at', 'pdf_file')
    list_filter = ('issued_at',)

    @admin.display(description='Ученик')
    def user_display(self, obj):
        u = obj.user_course.user
        return u.full_name or u.email or u.username

    @admin.display(description='Курс')
    def course_display(self, obj):
        return obj.user_course.course.title

    @admin.display(description='PDF')
    def pdf_link(self, obj):
        if obj.pdf_file:
            return format_html(
                '<a href="{}" target="_blank">Открыть PDF</a>', obj.pdf_file.url,
            )
        return '—'
