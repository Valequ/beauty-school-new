
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0007_usercourse_offline_start_date'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='format_type',
            field=models.CharField(choices=[('online', 'Онлайн'), ('offline', 'Офлайн'), ('hybrid', 'Гибридный')], default='online', max_length=20, verbose_name='Формат обучения'),
        ),
        migrations.AddField(
            model_name='order',
            name='payment_method',
            field=models.CharField(choices=[('card', 'Банковская карта'), ('cash', 'Наличными'), ('transfer', 'Банковский перевод'), ('installment', 'Рассрочка')], default=1, max_length=20, verbose_name='Способ оплаты'),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='order',
            name='status',
            field=models.CharField(choices=[('pending', 'Ожидает оплаты'), ('paid', 'Оплачен'), ('cancelled', 'Отменён')], default='pending', max_length=20),
        ),
    ]
