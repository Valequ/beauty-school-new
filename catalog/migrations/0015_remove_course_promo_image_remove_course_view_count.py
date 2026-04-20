
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0014_schedule'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='course',
            name='promo_image',
        ),
        migrations.RemoveField(
            model_name='course',
            name='view_count',
        ),
    ]
