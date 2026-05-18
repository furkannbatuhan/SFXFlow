from django.contrib import admin
from .models import Comment

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display  = ('audio_file', 'user', 'created_at', 'text')
    list_filter   = ('created_at',)
    search_fields = ('text', 'user__username', 'audio_file__title')
