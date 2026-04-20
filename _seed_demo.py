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
from certificates.models import Certificate
from certificates.pdf import build_certificate_file

U = get_user_model()


def clean():
    print('Чистим демо-данные…')
    GlobalFAQ.objects.filter(order__gte=900).delete()
    Certificate.objects.filter(user_course__user__email__startswith='demo_').delete()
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


    course_online = Course.objects.create(
        title='Демо: Визаж онлайн',
        slug='demo-visazh-online',
        course_type='master',
        short_description=(
            'Онлайн-программа по макияжу для начинающих мастеров. '
            '40 академических часов, разбор работ куратором.'
        ),
        full_description=(
            'Курс подойдёт тем, кто впервые берёт в руки кисти и хочет '
            'выстроить базовую технологию макияжа — от подготовки кожи до '
            'коррекции формы лица. Вся теория в видео, все практики — на '
            'собственных моделях с обратной связью куратора в течение 48 часов. '
            'По итогам курса ученик собирает портфолио из пяти работ и '
            'получает сертификат ООО «ПОЭТИКА-МЕДИКАЛ».'
        ),
        program=(
            'Подготовка и санитария\n'
            '- Санитарные нормы и рабочее место визажиста\n'
            '- Инструменты, кисти, спонжи, уход за ними\n'
            '- Гигиена, дезинфекция, работа с разным типом кожи\n'
            'Основы декоративной косметики\n'
            '- Типы кожи и подготовка перед макияжем\n'
            '- Колористика и подбор тонального средства\n'
            '- Хайлайтеры, румяна, контуринг\n'
            'Архитектура лица\n'
            '- Форма лица и коррекция тоном\n'
            '- Брови: прорисовка, цвет, окрашивание\n'
            '- Губы: контур, стойкость, подбор оттенка\n'
            'Техники макияжа\n'
            '- Дневной макияж\n'
            '- Вечерний smoky\n'
            '- Свадебный и фотомакияж с учётом освещения\n'
            'Портфолио и соцсети\n'
            '- Композиция фотосессии и подбор моделей\n'
            '- Оформление Instagram и Telegram\n'
            '- Работа с первыми клиентами и ценообразование'
        ),
        format='online',
        level='beginner',
        duration_hours=40,
        main_image='courses/demo-online.jpg',
        getcourse_link='https://getcourse.example.com/demo-makeup',
        total_classes=8,
        is_active=True,
        show_on_homepage=True,
    )
    Tariff.objects.create(
        course=course_online, name='Стандарт', price=15000, old_price=20000,
        features=(
            'Доступ к видео на 12 месяцев\n'
            'Письменная обратная связь куратора\n'
            'Доступ в чат потока\n'
            'Сертификат о прохождении'
        ),
        results=(
            'Портфолио из 5 работ\n'
            'Базовая технология дневного и вечернего макияжа\n'
            'Собственная палитра рабочих средств\n'
            'Готовность принимать первых клиентов'
        ),
        tariff_type='standard',
    )
    Tariff.objects.create(
        course=course_online, name='Премиум', price=25000,
        features=(
            'Всё, что входит в «Стандарт»\n'
            'Персональный куратор на связи 5 дней в неделю\n'
            'Голосовой разбор каждой практики\n'
            'Два индивидуальных Zoom-созвона'
        ),
        results=(
            'Портфолио из 10 работ\n'
            'Продвинутые техники (glass-skin, графика век, вечерний образ)\n'
            'Навык ведения клиента от консультации до повторной записи\n'
            'Сертификат с отметкой об углублённой программе'
        ),
        tariff_type='premium', is_featured=True,
    )

    course_offline = Course.objects.create(
        title='Демо: Трихология офлайн',
        slug='demo-trihologia-offline',
        course_type='master',
        short_description=(
            'Пятидневный офлайн-интенсив в студии на Арбате. '
            'Только практика — диагностика кожи головы, подбор ухода, массаж.'
        ),
        full_description=(
            'Курс рассчитан на практикующих парикмахеров и косметологов, '
            'которые хотят расширить услугу до полноценной трихологической '
            'консультации. Пять учебных дней по 6 часов — работа в парах и '
            'с приглашёнными моделями под наблюдением преподавателя.'
        ),
        program=(
            'Диагностика\n'
            '- Анатомия и физиология кожи головы\n'
            '- Работа с трихоскопом\n'
            '- Опрос клиента, выявление жалоб\n'
            'Основные состояния\n'
            '- Перхоть и виды себореи\n'
            '- Выпадение и типы алопеции\n'
            '- Чувствительная кожа и раздражения\n'
            'Средства и уход\n'
            '- Ампулы и сыворотки\n'
            '- Пилинги и маски\n'
            '- Индивидуальные схемы ухода\n'
            'Процедуры в студии\n'
            '- Техника трихологического массажа\n'
            '- Глубокое очищение\n'
            '- Коррекция плана ухода\n'
            'Работа с клиентом\n'
            '- Карта клиента и фиксация результатов\n'
            '- Повторные визиты и контроль динамики\n'
            '- Рекомендации по домашнему уходу'
        ),
        format='offline',
        level='intermediate',
        duration_hours=32,
        main_image='courses/demo-offline.jpg',
        total_classes=5,
        is_active=True,
        show_on_homepage=True,
    )
    Tariff.objects.create(
        course=course_offline, name='Базовый', price=28000,
        features=(
            '5 учебных дней по 6 часов в студии\n'
            'Раздаточный материал и рабочая тетрадь\n'
            'Доступ в общий чат группы\n'
            'Сертификат о прохождении'
        ),
        results=(
            'Уверенная диагностика состояния кожи головы\n'
            'Собственный протокол трихологической процедуры\n'
            'Карта клиента, готовая к использованию в работе\n'
            'Навык работы с трихоскопом'
        ),
        tariff_type='standard',
    )

    course_mixed = Course.objects.create(
        title='Демо: Тренер-методист (гибрид)',
        slug='demo-trener-gibrid',
        course_type='trainer',
        short_description=(
            'Гибридная программа для тех, кто хочет преподавать '
            'бьюти-дисциплины. Онлайн-теория и два офлайн-мастер-класса.'
        ),
        full_description=(
            'Курс объединяет методическую подготовку (онлайн) и практические '
            'офлайн-сессии. Ученик учится разбивать свой опыт на блоки, '
            'формулировать учебные цели, писать программу обучения и выходить '
            'к аудитории — от видео-урока до живого мастер-класса.'
        ),
        program=(
            'Роль тренера\n'
            '- Кого и чему учить, поиск своей ниши\n'
            '- Формулирование оффера\n'
            '- Позиционирование и личный бренд\n'
            'Методика обучения\n'
            '- Цели, задачи, измеримые критерии\n'
            '- Разминка, теория, практика, рефлексия\n'
            '- Домашние задания и обратная связь\n'
            'Форматы курсов\n'
            '- Видеоформат: свет, звук, монтаж\n'
            '- Офлайн-формат: аудитория, оборудование, расписание\n'
            '- Гибридные программы: сочетание форматов\n'
            'Организация и юриспруденция\n'
            '- Помещение, техника, расходные материалы\n'
            '- Лицензирование и договоры с учениками\n'
            '- Налоги, самозанятость, ИП, ООО\n'
            'Живые мастер-классы\n'
            '- Мастер-класс №1: разбор подготовленного занятия\n'
            '- Мастер-класс №2: проведение демо-урока с аудиторией\n'
            '- Анализ записи, работа над ошибками'
        ),
        format='mixed',
        level='advanced',
        duration_hours=60,
        main_image='courses/demo-mixed.jpg',
        getcourse_link='https://getcourse.example.com/demo-trainer',
        total_classes=12,
        is_active=True,
    )
    Tariff.objects.create(
        course=course_mixed, name='Полный', price=45000,
        features=(
            'Онлайн-блок — 8 видео-уроков и методические материалы\n'
            'Два офлайн-мастер-класса в студии\n'
            'Индивидуальный наставник на весь курс\n'
            'Разбор домашних заданий и итогового мастер-класса\n'
            'Сертификат тренера-методиста'
        ),
        results=(
            'Собственная методическая программа курса\n'
            'Готовый шаблон договора и офферной страницы\n'
            'Опыт проведения двух живых занятий\n'
            'Навык выстраивать обратную связь и план развития ученика'
        ),
        tariff_type='premium',
    )
    print(f'  courses: online+offline+mixed (3 шт)')

    order_active = Order.objects.create(
        user=client, course=course_online, tariff=course_online.tariffs.first(),
        amount=Decimal('15000.00'), payment_method='card',
        status='paid', paid_at=timezone.now() - timedelta(days=3),
        format_type='online',
    )
    uc_active = UserCourse.objects.create(
        user=client, course=course_online, tariff=order_active.tariff, order=order_active,
        total_lessons=8, total_classes=8,
        completed_classes=3, completed_lessons_count=3,
        is_completed=False,
    )

    order_done = Order.objects.create(
        user=client, course=course_mixed, tariff=course_mixed.tariffs.first(),
        amount=Decimal('45000.00'), payment_method='card',
        status='paid', paid_at=timezone.now() - timedelta(days=60),
        format_type='mixed',
    )
    uc_done = UserCourse.objects.create(
        user=client, course=course_mixed, tariff=order_done.tariff, order=order_done,
        total_lessons=12, total_classes=12,
        completed_classes=12, completed_lessons_count=12,
        is_completed=True, completed_at=timezone.now() - timedelta(days=5),
    )
    print(f'  orders: 1 активный + 1 завершённый')

    cert = Certificate.objects.create(user_course=uc_done, issued_by=admin)
    build_certificate_file(cert)
    print(f'  certificate: {cert.number} ({cert.pdf_file.size} bytes)')

    today = timezone.now().date()
    for delta_days, course in [(2, course_offline), (5, course_offline), (9, course_mixed)]:
        ScheduleSlot.objects.create(
            course=course,
            teacher_user=teacher,
            teacher=teacher.full_name,
            date=today + timedelta(days=delta_days),
            start_time='10:00',
            end_time='14:00',
            location='Студия «Арбат», Москва, ул. Арбат 15',
            max_students=6,
            status='active',
        )
    print(f'  schedule slots: 3 будущих')

    Review.objects.create(
        user=client, course=course_mixed, rating=5,
        text='Отличный курс! Преподаватель объясняет понятно.',
        is_approved=True, is_visible_on_main=True,
        approved_at=timezone.now() - timedelta(days=3),
    )
    Review.objects.create(
        user=client, course=course_online, rating=4,
        text='Хороший курс, но хотелось бы больше практики (на модерации).',
        is_approved=False,
    )
    print(f'  reviews: 2 (одобрен + на модерации)')

    faqs = [
        ('general', 'Как проходит обучение в Beauty School?',
         'Онлайн-курсы построены на видео-уроках с пожизненным доступом и обратной связью куратора. '
         'Офлайн-программы проходят в студии на Арбате: шесть учебных часов в день в составе небольшой группы. '
         'Гибридные курсы совмещают теорию онлайн и практику в студии.'),
        ('general', 'Какой документ я получу по окончании?',
         'По каждой завершённой программе выдаётся сертификат центра. Для курсов, предусматривающих '
         'дополнительное профессиональное образование, дополнительно оформляется диплом государственного '
         'образца с регистрацией в ФИС ФРДО.'),
        ('general', 'Можно ли оплатить обучение в рассрочку?',
         'Да. Доступна рассрочка без процентов на 2–3 платежа на любом тарифе. Первый платёж вносится '
         'при оформлении, остальные — по графику, согласованному с менеджером.'),
        ('master', 'Подойдёт ли курс, если у меня нет опыта в бьюти?',
         'Базовые программы для мастеров начинаются «с нуля»: мы даём теорию, санитарные нормы и ведём '
         'ученика через все отработки под присмотром куратора. Предыдущий опыт желателен, но не обязателен.'),
        ('master', 'Что входит в тариф «Премиум»?',
         'В Премиум добавляются персональный куратор на весь курс, индивидуальные Zoom-разборы работ '
         'и расширенное портфолио. Подробный перечень виден на странице каждого курса в блоке «Тарифы».'),
        ('trainer', 'Нужен ли опыт преподавания, чтобы пойти на «Тренер-методист»?',
         'Нет, программа рассчитана на практикующих мастеров, которые ещё не преподают. В первом блоке '
         'мы разбираем методику с нуля, а в двух офлайн-мастер-классах — закрепляем её на живой аудитории.'),
    ]
    for idx, (qtype, q, a) in enumerate(faqs):
        GlobalFAQ.objects.create(
            question_type=qtype,
            question=q,
            answer=a,
            order=900 + idx,
            is_active=True,
        )
    print(f'  FAQ: {len(faqs)} \u0437\u0430\u043f\u0438\u0441\u0435\u0439')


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
    print('  /                    — главная (FAQ, форма консультации)')
    print('  /catalog/for_masters/— каталог для мастеров')
    print('  /users/login/        — форма логина')
    print('  /users/profile/      — ЛК (разный для роли client/teacher/admin)')
    print('  /free-course/        — бесплатный мини-курс (нужен логин)')
    print('  (floating-чат снизу справа — на любой странице залогиненного)')
    print('  /admin/              — Django-админка (demo_admin)')
