from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('contact/', views.contact_view, name='contact'),
    path('submit-contact/', views.submit_contact_view, name='submit_contact'),
    path('delete-contact-message/', views.delete_contact_message_view, name='delete_contact_message'),
    path('update-status/', views.update_audio_status, name='update_audio_status'),
    path('create-folder/', views.create_folder_view, name='create_folder'),
    path('upload-audio/', views.upload_audio_view, name='upload_audio'),
    path('post-comment/', views.post_comment_view, name='post_comment'),
    path('delete-comment/', views.delete_comment_view, name='delete_comment'),
]
