from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('library', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='audiofile',
            name='tags',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
    ]
