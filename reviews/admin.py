from django.contrib import admin
from django.utils.html import format_html
from .models import Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'rating_stars', 'short_text', 'is_approved', 'is_visible_on_main', 'created_at')
    list_filter = ('is_approved', 'is_visible_on_main', 'rating')
    search_fields = ('user__full_name', 'user__email', 'course__title', 'text')
    list_editable = ('is_approved', 'is_visible_on_main')
    actions = ['approve', 'show_on_main']
    
    def rating_stars(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html('<span style="color: #CE9D52;">{}</span>', stars)
    rating_stars.short_description = 'Оценка'
    
    def short_text(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    short_text.short_description = 'Отзыв'
    
    def approve(self, request, queryset):
        queryset.update(is_approved=True)
    approve.short_description = "Одобрить отзывы"
    
    def show_on_main(self, request, queryset):
        queryset.update(is_visible_on_main=True)
    show_on_main.short_description = "Показать на главной"