from django.contrib import admin
from .models import Folder, AudioFile


@admin.register(Folder)
class FolderAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'parent', 'created_at')
    list_filter = ('owner',)
    search_fields = ('name',)


@admin.register(AudioFile)
class AudioFileAdmin(admin.ModelAdmin):
    list_display = ('title', 'folder', 'status', 'duration', 'uploaded_at')
    list_filter = ('status', 'folder')
    search_fields = ('title',)
