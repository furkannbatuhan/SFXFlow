from django.db import models


class Comment(models.Model):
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
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user} → {self.audio_file}: {self.text[:40]}'
