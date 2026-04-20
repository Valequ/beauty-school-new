"""
Views бесплатного мини-курса.

Флоу пользователя:
    /free-course/                      — лендинг со списком уроков и прогрессом
    /free-course/<slug>/theory/        — теория урока
    /free-course/<slug>/test/          — форма с вопросами
    /free-course/<slug>/test/submit/   — POST: проверка, сохранение прогресса,
                                         редирект на result
    /free-course/<slug>/result/        — результат последнего теста

Всё закрыто `@login_required` — мини-курс как лид-магнит для клиентской БД.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import FreeLesson, FreeQuestion, UserFreeProgress


def _user_progress_map(user):
    """
    Возвращает dict {lesson_id: UserFreeProgress} для текущего пользователя.

    Удобно шаблону: не надо делать N запросов в цикле по урокам.
    """
    return {p.lesson_id: p for p in UserFreeProgress.objects.filter(user=user)}


def _get_or_create_progress(user, lesson):
    progress, _ = UserFreeProgress.objects.get_or_create(user=user, lesson=lesson)
    return progress


def index(request):
    """
    Лендинг мини-курса. Доступен всем — анониму показываем список уроков
    и кнопку «Войдите, чтобы пройти». Логин требуется на уроки (theory/test),
    а на сам лендинг — нет, иначе шапка «Мини-курс» сразу редиректит
    не-залогиненного на форму входа, и он ничего не понимает.
    """
    lessons = list(FreeLesson.objects.prefetch_related('questions').all())
    progress_by_id = (
        _user_progress_map(request.user) if request.user.is_authenticated else {}
    )

    lesson_rows = []
    for lesson in lessons:
        progress = progress_by_id.get(lesson.id)
        lesson_rows.append({
            'lesson': lesson,
            'questions_count': lesson.questions.count(),
            'progress': progress,
            'is_completed': progress.is_completed if progress else False,
            'is_started': bool(progress),
        })

    total = len(lessons)
    done = sum(1 for r in lesson_rows if r['is_completed'])
    overall_percent = int(done / total * 100) if total else 0

    return render(request, 'free_course/index.html', {
        'lesson_rows': lesson_rows,
        'total_lessons': total,
        'completed_lessons': done,
        'overall_percent': overall_percent,
    })


@login_required
def lesson_theory(request, slug):
    """Теория урока + CTA «Приступить к тесту»."""
    lesson = get_object_or_404(FreeLesson, slug=slug)
    progress = _get_or_create_progress(request.user, lesson)

    if not progress.is_theory_read:
        progress.is_theory_read = True
        progress.save(update_fields=['is_theory_read'])

    return render(request, 'free_course/theory.html', {
        'lesson': lesson,
        'progress': progress,
        'theory_paragraphs': [p.strip() for p in lesson.theory_text.split('\n\n') if p.strip()],
    })


@login_required
def lesson_test(request, slug):
    """Форма теста. Если теория ещё не открыта — сначала на теорию."""
    lesson = get_object_or_404(FreeLesson, slug=slug)
    progress = _get_or_create_progress(request.user, lesson)

    if not progress.is_theory_read:
        messages.info(request, 'Сначала прочитайте теорию, потом приступайте к тесту.')
        return redirect(lesson.get_theory_url())

    questions = list(lesson.questions.prefetch_related('answers'))
    if not questions:
        messages.warning(request, 'Для этого урока ещё не добавлены вопросы. Попробуйте позже.')
        return redirect('free_course:index')

    return render(request, 'free_course/test.html', {
        'lesson': lesson,
        'questions': questions,
        'progress': progress,
    })


@login_required
@require_POST
def lesson_test_submit(request, slug):
    """
    Принимает ответы, считает процент правильных, фиксирует прогресс.

    Формат POST: `answer_<question_id>` = id выбранного варианта.
    Пропущенные вопросы считаются неправильными (не бросаем 400),
    чтобы UX не ломался из-за забытого радио.
    """
    lesson = get_object_or_404(FreeLesson, slug=slug)
    progress = _get_or_create_progress(request.user, lesson)
    questions = list(lesson.questions.prefetch_related('answers'))

    if not questions:
        messages.warning(request, 'В этом уроке нет вопросов.')
        return redirect('free_course:index')

    correct = 0
    session_answers = {}
    for question in questions:
        selected_raw = request.POST.get(f'answer_{question.id}')
        try:
            selected_id = int(selected_raw) if selected_raw else None
        except ValueError:
            selected_id = None
        session_answers[str(question.id)] = selected_id

        if selected_id:
            for answer in question.answers.all():
                if answer.id == selected_id and answer.is_correct:
                    correct += 1
                    break

    total = len(questions)
    score = int(round(correct / total * 100))
    passed = score >= lesson.pass_threshold

    progress.test_attempts += 1
    if score > progress.best_score:
        progress.best_score = score
    if passed:
        progress.is_test_passed = True
        if progress.completed_at is None:
            progress.completed_at = timezone.now()
    progress.save()

    request.session[f'free_course_last_attempt:{lesson.slug}'] = {
        'score': score,
        'correct': correct,
        'total': total,
        'passed': passed,
        'answers': session_answers,
    }

    return redirect('free_course:lesson_result', slug=lesson.slug)


@login_required
def lesson_result(request, slug):
    """Показывает результат последней попытки из сессии + ссылку на следующий урок."""
    lesson = get_object_or_404(FreeLesson, slug=slug)
    progress = _get_or_create_progress(request.user, lesson)

    attempt = request.session.get(f'free_course_last_attempt:{lesson.slug}')
    if not attempt:
        return redirect(lesson.get_test_url())

    breakdown = []
    for question in lesson.questions.prefetch_related('answers'):
        selected_id = attempt['answers'].get(str(question.id))
        correct_answer = next((a for a in question.answers.all() if a.is_correct), None)
        selected_answer = next((a for a in question.answers.all() if a.id == selected_id), None)
        breakdown.append({
            'question': question,
            'selected': selected_answer,
            'correct': correct_answer,
            'is_right': selected_answer and selected_answer.is_correct,
        })

    return render(request, 'free_course/result.html', {
        'lesson': lesson,
        'attempt': attempt,
        'breakdown': breakdown,
        'progress': progress,
        'next_lesson': lesson.next_lesson(),
    })
