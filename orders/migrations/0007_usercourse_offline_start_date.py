
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0006_remove_order_access_granted_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='offline_start_date',
            field=models.DateField(blank=True, help_text='Дата начала занятий для офлайн‑формата', null=True, verbose_name='Дата начала офлайн‑курса'),
        ),
    ]
