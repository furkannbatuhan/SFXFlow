import os
from functools import cached_property

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator


class Folder(models.Model):
    name = models.CharField(max_length=255)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='folders')
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subfolders',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @cached_property
    def full_path(self):
        if self.parent_id is None:
            return self.name
        return f"{self.parent.full_path} / {self.name}"

    @cached_property
    def total_file_count(self):
        count = len(self.files.all())
        for sub in self.subfolders.all():
            count += sub.total_file_count
        return count

    def __str__(self):
        return self.name


class AudioFile(models.Model):
    STATUS_CHOICES = [
        ('incelenecek', 'İncelenecek'),
        ('revize', 'Revize Bekliyor'),
        ('tamamlandi', 'Tamamlandı'),
    ]

    title = models.CharField(max_length=255)
    file = models.FileField(
        upload_to='sfx_library/',
        validators=[FileExtensionValidator(allowed_extensions=['wav', 'mp3'])],
    )
    tags = models.CharField(max_length=255, blank=True, default='')
    folder = models.ForeignKey(Folder, on_delete=models.CASCADE, related_name='files')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='incelenecek')
    duration = models.FloatField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    @property
    def file_extension(self):
        _, ext = os.path.splitext(self.file.name)
        return ext.lstrip('.').lower()

    @property
    def duration_display(self):
        if self.duration is None:
            return '--:--'
        total = int(self.duration)
        return f'{total // 60}:{total % 60:02d}'

    def __str__(self):
        return self.title
