
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='coursecategory',
            options={'ordering': ['order', 'name'], 'verbose_name': 'Категория курса для мастеров', 'verbose_name_plural': 'Категории курсов'},
        ),
        migrations.AddField(
            model_name='coursecategory',
            name='order',
            field=models.IntegerField(default=0, verbose_name='Порядок'),
        ),
        migrations.AddField(
            model_name='tariff',
            name='tariff_type',
            field=models.CharField(choices=[('basic', 'Базовый'), ('standard', 'Стандартный'), ('premium', 'Премиум')], default='basic', max_length=20, verbose_name='Тип тарифа'),
        ),
        migrations.AlterField(
            model_name='benefit',
            name='icon',
            field=models.CharField(blank=True, help_text='Название файла иконки (book_icon2.png, document_icon.png и т.д.)', max_length=100, verbose_name='Иконка'),
        ),
        migrations.AlterField(
            model_name='course',
            name='category',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='courses', to='catalog.coursecategory', verbose_name='Категория'),
        ),
        migrations.AlterField(
            model_name='course',
            name='format',
            field=models.CharField(choices=[('online', 'Онлайн'), ('offline', 'Офлайн'), ('mixed', 'Смешанный')], default='online', max_length=20, verbose_name='Формат обучения'),
        ),
        migrations.AlterField(
            model_name='course',
            name='main_image',
            field=models.ImageField(upload_to='courses/main/%Y/%m/', verbose_name='Основное изображение'),
        ),
        migrations.AlterField(
            model_name='course',
            name='promo_image',
            field=models.ImageField(blank=True, null=True, upload_to='courses/promo/%Y/%m/', verbose_name='Промо изображение'),
        ),
        migrations.AlterField(
            model_name='course',
            name='slug',
            field=models.SlugField(blank=True, unique=True, verbose_name='Slug'),
        ),
        migrations.AlterField(
            model_name='coursecategory',
            name='slug',
            field=models.SlugField(blank=True, unique=True, verbose_name='Slug'),
        ),
        migrations.AlterField(
            model_name='tariff',
            name='features',
            field=models.TextField(help_text='Каждый пункт с новой строки. Пример:\nЛекции "Введение в преподавательскую деятельность"\nВидеоурок "Наполнение вашего авторского курса"', verbose_name='Что входит'),
        ),
        migrations.AlterField(
            model_name='tariff',
            name='results',
            field=models.TextField(help_text='Каждый пункт с новой строки. Пример:\nДиплом "Преподаватель ДПО"\nПраво выдачи гос. дипломов', verbose_name='По окончанию'),
        ),
    ]
