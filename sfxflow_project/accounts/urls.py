from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('contact/', views.contact_view, name='contact'),
    path('update-status/', views.update_audio_status, name='update_audio_status'),
    path('create-folder/', views.create_folder_view, name='create_folder'),
    path('upload-audio/', views.upload_audio_view, name='upload_audio'),
    path('post-comment/', views.post_comment_view, name='post_comment'),
]
