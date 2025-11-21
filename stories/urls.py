from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('story/<int:pk>/', views.story_detail, name='story_detail'),
    path('story/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('story/<int:pk>/like/', views.like_story, name='like_story'),
    path('add/', views.add_story, name='add_story'),
]