from django.contrib import admin
from .models import City, University, Tag, Story

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ['name', 'city']
    list_filter = ['city']
    search_fields = ['name']

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'university', 'study_form', 'admission_year', 'is_published', 'created_date']
    list_filter = ['is_published', 'study_form', 'admission_year', 'university', 'tags']
    search_fields = ['title', 'text', 'author__username']
    filter_horizontal = ['tags']  # Для удобного выбора тегов
