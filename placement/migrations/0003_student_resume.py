from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('placement', '0002_notification'),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='resume',
            field=models.FileField(blank=True, null=True, upload_to='resumes/'),
        ),
    ]
