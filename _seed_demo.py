"""
Сидер демо-данных для локальной демонстрации проекта в браузере.

Все сущности помечены: users email начинается с `demo_`, курсы — «Демо: ...».
Удалить: `python _seed_demo.py --clean`.
"""
from __future__ import annotations

import os
import sys
from decimal import Decimal
from datetime import timedelta

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone

from catalog.models import Course, GlobalFAQ, Tariff
from orders.models import Order, UserCourse
from schedules.models import ScheduleSlot
from reviews.models import Review

U = get_user_model()


def clean():
    print('Чистим демо-данные…')
    GlobalFAQ.objects.filter(order__gte=900).delete()
    try:
        from certificates.models import Certificate
        Certificate.objects.filter(user_course__user__email__startswith='demo_').delete()
    except ImportError:
        pass
    UserCourse.objects.filter(user__email__startswith='demo_').delete()
    Order.objects.filter(user__email__startswith='demo_').delete()
    Review.objects.filter(user__email__startswith='demo_').delete()
    ScheduleSlot.objects.filter(teacher_user__email__startswith='demo_').delete()
    Order.objects.filter(course__title__startswith='Демо:').delete()
    Tariff.objects.filter(course__title__startswith='Демо:').delete()
    Course.objects.filter(title__startswith='Демо:').delete()
    U.objects.filter(email__startswith='demo_').delete()
    print('  готово')


def seed():
    # Создаём пользователей
    client = U.objects.create_user(
        username='demo_client', email='demo_client@test.local',
        password='demopass123', full_name='Анна Иванова',
        phone='+79000000011',
    )
    client.role = 'client'
    client.save()
    
    teacher = U.objects.create_user(
        username='demo_teacher', email='demo_teacher@test.local',
        password='demopass123', full_name='Мария Петрова',
        phone='+79000000012',
    )
    teacher.role = 'teacher'
    teacher.save()
    
    admin = U.objects.create_superuser(
        username='demo_admin', email='demo_admin@test.local',
        password='demopass123', full_name='Светлана Иванова',
    )
    print(f'  users: client={client.username} teacher={teacher.username} admin={admin.username}')

    # ========== 1. Ручная липоплатика (офлайн) ==========
    course_manual_lipo = Course.objects.create(
        title='Демо: Ручная липоплатика',
        slug='demo-ruchnaya-lipolitika',
        course_type='master',
        short_description=(
            'Офлайн-интенсив по ручной коррекции фигуры без аппаратов. '
            'Работа с жировыми отложениями, целлюлитом, моделирование силуэта.'
        ),
        full_description=(
            'Курс для косметологов и массажистов, которые хотят освоить '
            'глубокую проработку жировой ткани и лимфодренаж. Техники работают '
            'на лице, животе, бёдрах, ягодицах. Только практика — без пилингов и инъекций.'
        ),
        program=(
            'Анатомия жировой ткани и лимфоток\n'
            '- Типы жировых отложений\n'
            '- Лимфодренажные пути и застойные зоны\n'
            'Техники ручного воздействия\n'
            '- Глубокое разминание, пощипывание, скручивание\n'
            '- Вакуумный массаж (банками)\n'
            '- Работа с отёками и фиброзом\n'
            'Коррекция проблемных зон\n'
            '- Живот: липолитический массаж\n'
            '- Бёдра и ягодицы: anti-целлюлит\n'
            '- Руки и спина: подтяжка и рельеф\n'
            'Алгоритм процедуры\n'
            '- Разогрев, диагностика, воздействие\n'
            '- Противопоказания и ограничения\n'
            '- Домашние рекомендации клиенту'
        ),
        format='offline',
        level='advanced',
        duration_hours=48,
        main_image='courses/demo-manual-lipo.jpg',
        total_classes=8,
        is_active=True,
        show_on_homepage=True,
    )
    Tariff.objects.create(
        course=course_manual_lipo, name='Базовый', price=35000,
        features=(
            '8 учебных дней в студии\n'
            'Раздаточный материал\n'
            'Доступ в чат группы\n'
            'Сертификат о прохождении'
        ),
        results=(
            'Протокол ручной коррекции фигуры\n'
            'Навык работы с жировыми отложениями\n'
            'Готовая услуга для внедрения в прайс'
        ),
        tariff_type='standard', is_featured=True,
    )
    Tariff.objects.create(
        course=course_manual_lipo, name='Премиум', price=55000,
        features=(
            'Всё из "Базового"\n'
            'Персональный куратор-наставник\n'
            'Отработка на модели под наблюдением\n'
            'Чек-листы протоколов в подарок'
        ),
        results=(
            'Уверенное владение 4 техниками\n'
            'Возможность проводить курсы для мастеров\n'
            'Фирменный сертификат с печатью'
        ),
        tariff_type='premium',
    )
    print(f'  1. Ручная липоплатика — ok')

    # ========== 2. SPA-массаж (офлайн) ==========
    course_spa = Course.objects.create(
        title='Демо: SPA-массаж',
        slug='demo-spa-massage',
        course_type='master',
        short_description=(
            'Полное погружение в SPA-ритуалы: техники массажа, обёртывания, '
            'ароматерапия. Работа с телом и энергией.'
        ),
        full_description=(
            'Курс для тех, кто хочет добавить в прайс премиальные SPA-услуги. '
            'Изучаем массажные техники разных стран мира, работу с эфирными '
            'маслами, стоун-терапию, обёртывания и скрабирование.'
        ),
        program=(
            'SPA-философия и подготовка пространства\n'
            '- Ароматы, музыка, освещение\n'
            '- Этикет и встреча клиента\n'
            'Классические SPA-техники\n'
            '- Шведский SPA-массаж\n'
            '- Балийский массаж\n'
            '- Ломи-ломи (гавайский)\n'
            '- Стоун-терапия (горячие камни)\n'
            'Обёртывания и скрабы\n'
            '- Водорослевое обёртывание\n'
            '- Шоколадное обёртывание\n'
            '- Солевые и кофейные скрабы\n'
            'Ароматерапия\n'
            '- Подбор эфирных масел\n'
            '- Составление SPA-программы под клиента'
        ),
        format='offline',
        level='beginner',
        duration_hours=40,
        main_image='courses/demo-spa.jpg',
        total_classes=7,
        is_active=True,
        show_on_homepage=True,
    )
    Tariff.objects.create(
        course=course_spa, name='Стандарт', price=28000,
        features=(
            '7 учебных дней в студии\n'
            'Набор эфирных масел для практики\n'
            'Доступ в закрытый чат'
        ),
        results=(
            'Готовые SPA-программы: 3 вида массажа + 2 обёртывания\n'
            'Навык работы с камнями и маслами'
        ),
        tariff_type='standard',
    )
    print(f'  2. SPA-массаж — ok')

    # ========== 3. Классические техники (онлайн) ==========
    course_classic = Course.objects.create(
        title='Демо: Классические техники массажа',
        slug='demo-classic-techniques',
        course_type='master',
        short_description=(
            'База массажа для новичков и практикующих. '
            'Научитесь уверенно делать классический массаж всего тела.'
        ),
        full_description=(
            'Курс построен на отработке приёмов: поглаживание, растирание, '
            'разминание, вибрация. Разбираем анатомию мышц, зоны риска, '
            'противопоказания. Учимся выстраивать сеанс без вреда для спины.'
        ),
        program=(
            'Основы классического массажа\n'
            '- Показания и противопоказания\n'
            '- Эргономика и подготовка рук\n'
            'Приёмы классики\n'
            '- Поглаживание (поверхностное и глубокое)\n'
            '- Растирание (крестообразное, пиление)\n'
            '- Разминание (ординарное, двойное кольцевое)\n'
            '- Вибрация (пунктирная, лабильная)\n'
            'Анатомические зоны\n'
            '- Массаж спины и шеи\n'
            '- Массаж рук и плечевого пояса\n'
            '- Массаж ног и стоп\n'
            '- Массаж живота и груди'
        ),
        format='online',
        level='beginner',
        duration_hours=30,
        main_image='courses/demo-classic.jpg',
        getcourse_link='https://getcourse.example.com/demo-classic',
        total_classes=10,
        is_active=True,
    )
    Tariff.objects.create(
        course=course_classic, name='Базовый', price=12000,
        features=(
            'Видео-лекции с доступом 12 месяцев\n'
            'Чат с куратором\n'
            'Сертификат'
        ),
        results=(
            'Уверенное знание 4 приёмов массажа\n'
            'Готовность к работе в салоне'
        ),
        tariff_type='basic',
    )
    print(f'  3. Классические техники — ok')

    # ========== 4. Ручная липосакция (офлайн) ==========
    course_lipo = Course.objects.create(
        title='Демо: Ручная липосакция (безоперационная)',
        slug='demo-ruchnaya-liposaktsiya',
        course_type='master',
        short_description=(
            'Интенсив по коррекции локальных жировых ловушек. '
            'Липолитический массаж, вакуумные банки, ручное моделирование.'
        ),
        full_description=(
            'Программа для продвинутых мастеров. Изучаем точечное воздействие '
            'на жировые отложения в зонах живота, галифе, коленей, рук. '
            'Добавляем техники лимфодренажа и постизометрической релаксации.'
        ),
        program=(
            'Диагностика жировых ловушек\n'
            '- Типы целлюлита и фиброза\n'
            '- Картирование проблемных зон\n'
            'Инструментальные техники\n'
            '- Вакуумно-роликовый массаж\n'
            '- Миофасциальное воздействие\n'
            '- Перкуссионные методики\n'
            'Ручные приёмы\n'
            '- Щипковый липомассаж\n'
            '- Скручивание и раскатывание\n'
            '- Глубокое разминание\n'
            'Послепроцедурный уход\n'
            '- Рекомендации по питанию\n'
            '- Домашние упражнения и лимфодренаж'
        ),
        format='offline',
        level='advanced',
        duration_hours=36,
        main_image='courses/demo-lipo.jpg',
        total_classes=6,
        is_active=True,
    )
    Tariff.objects.create(
        course=course_lipo, name='Стандарт', price=39000,
        features=(
            '6 очных занятий в студии\n'
            'Раздаточные материалы\n'
            'Чат поддержки 24/7'
        ),
        results=(
            'Готовая услуга "безоперационная липосакция"\n'
            'Устойчивый результат у первых 5 клиентов'
        ),
        tariff_type='standard', is_featured=True,
    )
    print(f'  4. Ручная липосакция — ok')

    # Создаём заказы
    order_active = Order.objects.create(
        user=client, course=course_manual_lipo, tariff=course_manual_lipo.tariffs.first(),
        amount=Decimal('35000.00'), payment_method='card',
        status='paid', paid_at=timezone.now() - timedelta(days=3),
        format_type='offline',
    )
    uc_active = UserCourse.objects.create(
        user=client, course=course_manual_lipo, tariff=order_active.tariff, order=order_active,
        total_classes=8,
        completed_classes=2,
        is_completed=False,
    )

    order_done = Order.objects.create(
        user=client, course=course_classic, tariff=course_classic.tariffs.first(),
        amount=Decimal('12000.00'), payment_method='card',
        status='paid', paid_at=timezone.now() - timedelta(days=30),
        format_type='online',
    )
    uc_done = UserCourse.objects.create(
        user=client, course=course_classic, tariff=order_done.tariff, order=order_done,
        total_classes=10,
        completed_classes=10,
        is_completed=True, completed_at=timezone.now() - timedelta(days=2),
    )
    print(f'  orders: 1 активный + 1 завершённый')

    # Расписание
    today = timezone.now().date()
    for delta_days, course in [(2, course_manual_lipo), (5, course_spa), (9, course_lipo)]:
        ScheduleSlot.objects.create(
            course=course,
            teacher_user=teacher,
            teacher=teacher.full_name,
            date=today + timedelta(days=delta_days),
            start_time='10:00',
            end_time='14:00',
            location='Студия Beauty School, г. Миасс',
            max_students=8,
            status='active',
        )
    print(f'  schedule slots: 3 будущих')

    # Отзывы
    Review.objects.create(
        user=client, course=course_manual_lipo, rating=5,
        text='Отличный интенсив! За 6 занятий ушли объёмы с живота на 2 см.',
        is_approved=True, is_visible_on_main=True,
        approved_at=timezone.now() - timedelta(days=1),
    )
    Review.objects.create(
        user=client, course=course_classic, rating=4,
        text='Хорошая база, всё понятно. Жаль мало практики в онлайне.',
        is_approved=True,
    )
    print(f'  reviews: 2 отзыва')

    # FAQ
    faqs = [
        ('general', 'Подойдёт ли курс "Ручная липоплатика" без медицинского образования?',
         'Да, курс разработан специально для косметологов и массажистов без врачебного диплома. Освоить техники можно с любым профильным образованием beauty-сферы.'),
        ('general', 'Выдаётся ли сертификат после курса?',
         'Да, после каждого курса вы получаете сертификат установленного образца. Для программ с гос. лицензией — диплом с внесением в ФИС ФРДО.'),
        ('master', 'Сколько длится обучение на SPA-массажиста?',
         '7 учебных дней в студии + 14 дней самостоятельной отработки. По окончании вы сможете проводить SPA-программы любой сложности.'),
        ('master', 'Можно ли оплатить обучение в рассрочку?',
         'Да, рассрочка без процентов доступна на любой тариф. Первый платёж — 50%.'),
    ]
    for idx, (qtype, q, a) in enumerate(faqs):
        GlobalFAQ.objects.create(
            question_type=qtype,
            question=q,
            answer=a,
            order=900 + idx,
            is_active=True,
        )
    print(f'  FAQ: {len(faqs)} записей')


if __name__ == '__main__':
    if '--clean' in sys.argv:
        clean()
        sys.exit(0)
    clean()
    seed()
    print()
    print('=' * 60)
    print('ДЕМО-ДАННЫЕ ГОТОВЫ')
    print('=' * 60)
    print()
    print('  Клиент:       username=demo_client       password=demopass123')
    print('  Преподаватель:username=demo_teacher      password=demopass123')
    print('  Админ:        username=demo_admin        password=demopass123')
    print()
    print('Что посмотреть:')
    print('  /                    — главная')
    print('  /catalog/for_masters/— каталог для мастеров')
    print('  /users/login/        — форма логина')
    print('  /users/profile/      — ЛК')

