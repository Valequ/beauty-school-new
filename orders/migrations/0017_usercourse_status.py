
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0016_usercourse_completed_classes_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='status',
            field=models.CharField(choices=[('active', 'Активен'), ('completed', 'Завершён'), ('cancelled', 'Отменён')], default='active', max_length=20, verbose_name='Статус курса'),
        ),
    ]
