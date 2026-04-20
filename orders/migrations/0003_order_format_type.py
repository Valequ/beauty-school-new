
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0002_remove_offlineschedule_course_alter_order_options_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='format_type',
            field=models.CharField(choices=[('ofline', 'оффлайн'), ('online', 'онлайн')], default=1, max_length=20),
            preserve_default=False,
        ),
    ]
