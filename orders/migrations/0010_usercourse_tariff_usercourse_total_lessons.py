
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0014_schedule'),
        ('orders', '0009_alter_order_amount_alter_order_format_type_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='tariff',
            field=models.ForeignKey(default=1, on_delete=django.db.models.deletion.CASCADE, to='catalog.tariff'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='usercourse',
            name='total_lessons',
            field=models.IntegerField(default=0),
        ),
    ]
