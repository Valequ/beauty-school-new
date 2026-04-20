"""
Сигналы приложения orders.

Главная задача — автоматически проставлять `UserCourse.is_completed=True`,
как только пользователь отметил все уроки/занятия пройденными. Раньше для
оффлайна это делал `Booking.save()` руками, для онлайна — никто. Теперь
обе ветки сходятся в одном `post_save`-обработчике на `UserLesson`, плюс
дополнительный обработчик на `Booking` для офлайновой ветки. Так:

* отзыв можно оставить сразу после фактического прохождения курса
  (Iteration 4 ТЗ-2.1) — view `create_review` проверяет именно `is_completed`;
* админу не нужно «руками» помечать курс — статус всегда отражает данные.
"""

import logging

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import UserCourse, UserLesson

logger = logging.getLogger(__name__)


def _mark_course_completed_if_finished(user_course: UserCourse) -> None:
    """
    Если все уроки/занятия пройдены — переводит курс в `is_completed=True`.

    Идемпотентно: повторный вызов на уже завершённом курсе ничего не делает.
    """
    if user_course.is_completed:
        return

    if user_course.course.format == 'online':
        target = user_course.total_lessons
        done = user_course.completed_lessons_count
    else:
        target = user_course.total_classes
        done = user_course.completed_classes

    if target <= 0 or done < target:
        return

    user_course.is_completed = True
    user_course.completed_at = timezone.now()
    user_course.save(update_fields=['is_completed', 'completed_at'])
    logger.info(
        'UserCourse #%s (%s) автоматически помечен как завершённый',
        user_course.pk, user_course.course.title,
    )


@receiver(post_save, sender=UserLesson)
def auto_complete_online_course(sender, instance, **kwargs):
    """После сохранения урока проверяем, не пройден ли курс целиком."""
    user_course = instance.user_course
    if user_course is None:
        return
    _mark_course_completed_if_finished(user_course)


@receiver(post_save, sender=UserCourse)
def auto_complete_on_progress_update(sender, instance, **kwargs):
    """
    Подстраховка: если кто-то правит счётчики напрямую (через админку,
    Booking.save() и т.п.) — тоже проверим завершённость.

    Защита от рекурсии: переход в `is_completed=True` мы делаем через
    `save(update_fields=[...])`, что снова дёргает post_save. Без guard-а
    был бы бесконечный цикл — но _mark_course_completed_if_finished
    возвращается сразу, если is_completed уже True.
    """
    _mark_course_completed_if_finished(instance)
