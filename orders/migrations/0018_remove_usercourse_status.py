
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0017_usercourse_status'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='usercourse',
            name='status',
        ),
    ]
