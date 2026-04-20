from django.db import models
from django.utils.text import slugify
from django.urls import reverse

class CourseCategory(models.Model):
    """Категории курсов"""
    name = models.CharField('Название категории', max_length=200)
    slug = models.SlugField('Slug', unique=True, blank=True)
    order = models.IntegerField('Порядок', default=0)
    
    class Meta:
        verbose_name = 'Категория курса'
        verbose_name_plural = 'Категории курсов'
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Course(models.Model):
    """Основная модель курса"""
    COURSE_TYPES = [
        ('trainer', 'Для тренеров'),
        ('master', 'Для мастеров'),
    ]
    
    FORMAT_CHOICES = [
        ('online', 'Онлайн'),
        ('offline', 'Офлайн'),
        ('mixed', 'Смешанный'),
    ]
    
    LEVEL_CHOICES = [
        ('beginner', 'С нуля'),
        ('advanced', 'Повышение квалификации'),
        ('professional', 'Профессиональный'),
    ]
    
    title = models.CharField('Название курса', max_length=200)
    slug = models.SlugField('Slug', unique=True, blank=True)
    course_type = models.CharField('Тип курса', max_length=20, choices=COURSE_TYPES)
    short_description = models.TextField('Краткое описание')
    full_description = models.TextField('Полное описание', blank=True)
    
    program = models.TextField(
        'Программа обучения',
        blank=True,
        help_text='Введите программу по блокам. Формат:\nНазвание блока\n• Пункт 1\n• Пункт 2\n\nНазвание блока 2\n• Пункт 1\n• Пункт 2'
    )
    total_classes = models.PositiveIntegerField(
        'Общее количество занятий',
        null=True,
        blank=True,
        help_text='Для офлайн‑курсов — общее количество занятий',
        default=0
    )
    category = models.ForeignKey(
        CourseCategory, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name='Категория',
        related_name='courses'
    )
    
    format = models.CharField('Формат обучения', max_length=20, choices=FORMAT_CHOICES, default='online')
    level = models.CharField('Уровень', max_length=20, choices=LEVEL_CHOICES, default='beginner')
    duration_hours = models.IntegerField('Длительность (часов)', default=72)
    
    main_image = models.ImageField(
        'Основное изображение', 
        upload_to='courses/main/%Y/%m/', 
        help_text='Загрузите изображение с компьютера. Рекомендуемый размер: 600x400px'
    )

    is_active = models.BooleanField('Активен', default=True)
    is_featured = models.BooleanField('Рекомендуемый', default=False)
    
    getcourse_link = models.URLField(
        'Ссылка на GetCourse',
        blank=True,
        help_text='Куда отправлять ученика после покупки онлайн-курса. '
                  'Пока можно положить любую ссылку-заглушку — например, '
                  'https://example.getcourse.ru/course-slug.'
    )

    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    show_on_homepage = models.BooleanField(
        'Показывать на главной', 
        default=False,
        help_text='Отметьте, чтобы показать этот курс в блоке "Популярные направления" на главной странице'
    )
    home_page_order = models.IntegerField(
        'Порядок на главной', 
        default=0,
        help_text='Чем меньше число, тем выше курс будет на главной (0 - самый верхний)'
    )
    
    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('course_detail', kwargs={'slug': self.slug})
    
    def get_min_price(self):
        """Минимальная цена среди тарифов"""
        tariffs = self.tariffs.all()
        if tariffs.exists():
            return min(tariff.price for tariff in tariffs)
        return 0
    
    def get_program_blocks(self):
        if not self.program:
            return []
        
        blocks = []
        current_block = None
        
        for line in self.program.strip().split('\n'):
            line = line.strip()
            if not line:
                continue
                
            if not (line.startswith('•') or line.startswith('-') or line.startswith('*')):
                if current_block:
                    blocks.append(current_block)
                current_block = {
                    'title': line,
                    'items': []
                }
            elif current_block:
                item = line.lstrip('•-* ')
                if item: 
                    current_block['items'].append(item)
        
        if current_block:
            blocks.append(current_block)
        
        return blocks
    
    def get_global_faqs(self):
        return GlobalFAQ.objects.filter(
            question_type=self.course_type,
            is_active=True
        ).order_by('order')
    
    @classmethod
    def get_faqs_by_type(cls, course_type):
        """Статический метод для получения FAQ по типу курса"""
        return GlobalFAQ.objects.filter(
            question_type=course_type,
            is_active=True
        ).order_by('order')
    
    @classmethod
    def get_homepage_courses(cls, limit=3):
        return cls.objects.filter(
            course_type='master',
            is_active=True,
            show_on_homepage=True
        ).order_by(
            'home_page_order',
            '-created_at'
        )[:limit]


class Benefit(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='benefits')
    title = models.CharField('Заголовок', max_length=200)
    description = models.TextField('Описание')
    icon = models.CharField('Иконка', max_length=100, blank=True, 
                           help_text='Название файла иконки (book_icon2.png, document_icon.png и т.д.)')
    order = models.IntegerField('Порядок', default=0)
    
    class Meta:
        verbose_name = 'Преимущество'
        verbose_name_plural = 'Преимущества'
        ordering = ['order']
    
    def __str__(self):
        return self.title


class Tariff(models.Model):
    """Тарифы курса"""
    TARIFF_TYPES = [
        ('basic', 'Базовый'),
        ('standard', 'Стандартный'),
        ('premium', 'Премиум'),
    ]
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='tariffs')
    name = models.CharField('Название тарифа', max_length=100)
    price = models.IntegerField('Цена')
    old_price = models.IntegerField('Старая цена', null=True, blank=True)
    features = models.TextField('Что входит', 
                               help_text='Каждый пункт с новой строки. Пример:\nЛекции "Введение в преподавательскую деятельность"\nВидеоурок "Наполнение вашего авторского курса"')
    results = models.TextField('По окончанию', 
                              help_text='Каждый пункт с новой строки. Пример:\nДиплом "Преподаватель ДПО"\nПраво выдачи гос. дипломов')
    is_featured = models.BooleanField('Выделенный тариф', default=False)
    tariff_type = models.CharField('Тип тарифа', max_length=20, choices=TARIFF_TYPES, default='basic')
    order = models.IntegerField('Порядок', default=0)
    
    class Meta:
        verbose_name = 'Тариф'
        verbose_name_plural = 'Тарифы'
        ordering = ['order']
    
    def __str__(self):
        return f"{self.course.title} - {self.name}"
    
    def get_features_list(self):
        """Преобразует текст в список пунктов"""
        if self.features:
            return [line.strip() for line in self.features.split('\n') if line.strip()]
        return []
    
    def get_result_list(self):
        """Преобразует текст в список пунктов"""
        if self.results:
            return [line.strip() for line in self.results.split('\n') if line.strip()]
        return []


class GlobalFAQ(models.Model):
    """Глобальные FAQ для всех курсов определенного типа"""
    FAQ_TYPE_CHOICES = [
        ('master', 'Для мастеров'),
        ('trainer', 'Для тренеров'),
        ('general', 'Общие вопросы'),
    ]
    
    question_type = models.CharField(
        'Тип вопросов', 
        max_length=20, 
        choices=FAQ_TYPE_CHOICES,
        default='general'
    )
    question = models.TextField('Вопрос')
    answer = models.TextField('Ответ')
    order = models.IntegerField('Порядок', default=0)
    is_active = models.BooleanField('Активен', default=True)
    
    class Meta:
        verbose_name = 'Глобальный FAQ'
        verbose_name_plural = 'Глобальные FAQ'
        ordering = ['question_type', 'order', 'id']
    
    def __str__(self):
        return f"{self.get_question_type_display()}: {self.question[:50]}..."


from django.utils import timezone
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid


class Lesson(models.Model):
    """Уроки курса"""
    course = models.ForeignKey(
        'Course', 
        on_delete=models.CASCADE, 
        related_name='lessons',
        verbose_name='Курс'
    )
    title = models.CharField('Название урока', max_length=200)
    description = models.TextField('Описание', blank=True)
    content = models.TextField('Содержание урока', blank=True)
    video_url = models.URLField('Ссылка на видео', blank=True)
    video_file = models.FileField('Видео файл', upload_to='lessons/videos/', blank=True, null=True)
    materials = models.FileField('Материалы', upload_to='lessons/materials/', blank=True, null=True)
    order = models.IntegerField('Порядок', default=0)
    duration_minutes = models.IntegerField('Длительность (мин)', default=0)
    
    class Meta:
        verbose_name = 'Урок'
        verbose_name_plural = 'Уроки'
        ordering = ['course', 'order']
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Schedule(models.Model):
    """Расписание офлайн-занятий"""
    course = models.ForeignKey(
        Course, 
        on_delete=models.CASCADE, 
        related_name='schedules',
        verbose_name='Курс'
    )
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания', blank=True, null=True)
    places_available = models.IntegerField('Свободных мест', default=0)
    places_total = models.IntegerField('Всего мест', default=0)
    location = models.CharField('Место проведения', max_length=255, blank=True)
    teacher = models.CharField('Преподаватель', max_length=100, blank=True)
    is_active = models.BooleanField('Активно', default=True)
    
    class Meta:
        verbose_name = 'Расписание'
        verbose_name_plural = 'Расписания'
        ordering = ['start_date']
    
    def __str__(self):
        return f"{self.course.title} - {self.start_date.strftime('%d.%m.%Y')}"
    
    def has_available(self):
        return self.places_available > 0