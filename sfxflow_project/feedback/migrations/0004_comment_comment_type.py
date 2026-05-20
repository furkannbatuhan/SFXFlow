from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('feedback', '0003_comment_deleted_at_comment_deleted_by_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='comment',
            name='comment_type',
            field=models.CharField(
                choices=[('text', 'Metin Yorumu'), ('voice', 'Sesli Yorum')],
                default='text',
                max_length=5,
            ),
        ),
    ]
