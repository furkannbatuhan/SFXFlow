from django.db import models


class ContactMessage(models.Model):
    sender = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE,
        related_name='contact_messages',
    )
    combined_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.sender} — {self.created_at:%Y-%m-%d %H:%M}'


class Comment(models.Model):
    TYPE_TEXT  = 'text'
    TYPE_VOICE = 'voice'
    TYPE_CHOICES = [
        (TYPE_TEXT,  'Metin Yorumu'),
        (TYPE_VOICE, 'Sesli Yorum'),
    ]

    audio_file = models.ForeignKey(
        'library.AudioFile',
        on_delete=models.CASCADE,
        related_name='comments',
    )
    user = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE,
        related_name='audio_comments',
    )
    text = models.TextField(blank=True)
    voice_note = models.FileField(upload_to='voice_notes/', null=True, blank=True)
    comment_type = models.CharField(
        max_length=5,
        choices=TYPE_CHOICES,
        default=TYPE_TEXT,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    is_deleted = models.BooleanField(default=False)
    deleted_by = models.ForeignKey(
        'auth.User',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='deleted_comments',
    )
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user} → {self.audio_file}: {self.text[:40]}'
