from django.shortcuts import get_object_or_404

from .models import Story


def get_published_story(pk):
    return get_object_or_404(Story, pk=pk, is_published=True)
