from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from catalog import models
from .models import Review
from orders.models import UserCourse
from django.urls import reverse

# @login_required
# def create_review(request):
#     if request.method == 'POST':
#         course_id = request.POST.get('course_id')
#         rating = request.POST.get('rating')
#         text = request.POST.get('text')

#         user_course = UserCourse.objects.filter(
#             user=request.user,
#             course_id=course_id,
#             is_completed=True
#         ).first()
        
#         if not user_course:
#             messages.error(request, 'Вы можете оставить отзыв только на завершенный курс')
#             return redirect('profile')
        
#         existing_review = Review.objects.filter(
#             user=request.user,
#             course_id=course_id
#         ).first()
        
#         if existing_review:
            
#             messages.error(request, 'Вы уже оставляли отзыв на этот курс')
#             return redirect('profile')
        
#         review = Review.objects.create(
#             user=request.user,
#             course_id=course_id,
#             rating=rating,
#             text=text
#         )
        
#         if request.headers.get('x-requested-with') == 'XMLHttpRequest':
#             return JsonResponse({'success': True, 'message': 'Отзыв отправлен на модерацию. Спасибо!'})
#         return redirect(reverse('profile') + '#reviews-section')
    
#     return redirect('profile')


@login_required
def create_review(request):
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        rating = request.POST.get('rating')
        text = request.POST.get('text')
        
        # Простая проверка на заполнение
        if not all([course_id, rating, text]):
            messages.error(request, 'Пожалуйста, заполните все поля')
            return redirect('profile')
        
        user_course = UserCourse.objects.filter(
            user=request.user,
            course_id=course_id,
            is_completed=True
        ).first()
        
        if not user_course:
            messages.error(request, 'Вы можете оставить отзыв только на завершенный курс')
            return redirect('profile')
        
        existing_review = Review.objects.filter(
            user=request.user,
            course_id=course_id
        ).first()
        
        if existing_review:
            messages.error(request, 'Вы уже оставляли отзыв на этот курс')
            return redirect('profile')
        
        Review.objects.create(
            user=request.user,
            course_id=course_id,
            rating=rating,
            text=text
        )
        
        messages.success(request, 'Отзыв отправлен на модерацию. Спасибо!')
        return redirect(reverse('profile') + '#reviews-section')
    
    return redirect('profile')


@login_required
@require_POST
def delete_review(request, review_id):
    """Удаление отзыва"""
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    messages.success(request, 'Отзыв удален')
    return redirect(reverse('profile') + '#reviews-section')


def course_reviews(request, course_slug):
    """Отзывы на странице курса"""
    from catalog.models import Course
    course = get_object_or_404(Course, slug=course_slug)
    
    reviews = Review.objects.filter(
        course=course,
        is_approved=True
    ).select_related('user').order_by('-created_at')
    
    paginator = Paginator(reviews, 5)
    page = request.GET.get('page')
    reviews_page = paginator.get_page(page)
    
    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0
    
    rating_counts = {
        i: reviews.filter(rating=i).count() 
        for i in range(1, 6)
    }
    
    context = {
        'course': course,
        'reviews': reviews_page,
        'total_reviews': total_reviews,
        'avg_rating': round(avg_rating, 1),
        'rating_counts': rating_counts,
    }
    
    return render(request, 'reviews/course_reviews.html', context)