from django.contrib import admin
from .models import Comment

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'story', 'created_date']
    list_filter = ['created_date']
    search_fields = ['text', 'author__username', 'story__title']