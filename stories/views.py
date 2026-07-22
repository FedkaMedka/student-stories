from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import Story, University, Tag
from .forms import StoryForm
from comments.models import Comment


def home(request):
    stories = Story.objects.filter(is_published=True).order_by('-created_date')

    # Фильтрация по поисковому запросу
    query = request.GET.get('q')
    if query:
        stories = stories.filter(
            Q(title__icontains=query) |
            Q(text__icontains=query) |
            Q(university__name__icontains=query) |
            Q(tags__name__icontains=query)
        ).distinct()

    # Фильтрация по университету
    university_id = request.GET.get('university')
    if university_id:
        try:
            stories = stories.filter(university_id=int(university_id))
        except (TypeError, ValueError):
            university_id = ''

    # Фильтрация по тегу
    tag_id = request.GET.get('tag')
    if tag_id:
        try:
            stories = stories.filter(tags__id=int(tag_id))
        except (TypeError, ValueError):
            tag_id = ''

    # Фильтрация по году поступления
    year = request.GET.get('year')
    if year:
        try:
            stories = stories.filter(admission_year=int(year))
        except (TypeError, ValueError):
            year = ''

    stories = stories[:20]

    universities = University.objects.all()
    tags = Tag.objects.all()
    years = Story.objects.filter(is_published=True).values_list('admission_year', flat=True).distinct().order_by(
        '-admission_year')

    return render(request, 'stories/index.html', {
        'stories': stories,
        'universities': universities,
        'tags': tags,
        'years': years,
        'selected_university': university_id,
        'selected_tag': tag_id,
        'selected_year': year,
        'search_query': query or ''
    })


def story_detail(request, pk):
    story = get_object_or_404(Story, pk=pk, is_published=True)
    story.views += 1
    story.save()
    comments = story.comments.all().order_by('created_date')

    # Проверяем, лайкнул ли пользователь эту историю
    user_liked = False
    if request.user.is_authenticated:
        user_liked = story.likes.filter(id=request.user.id).exists()

    return render(request, 'stories/story_detail.html', {
        'story': story,
        'comments': comments,
        'user_liked': user_liked
    })


@login_required
def add_comment(request, pk):
    story = get_object_or_404(Story, pk=pk, is_published=True)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Comment.objects.create(
                story=story,
                author=request.user,
                text=text
            )
        else:
            messages.error(request, 'Комментарий не может быть пустым.')
    return redirect('story_detail', pk=pk)


@login_required
def add_story(request):
    if request.method == 'POST':
        form = StoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.author = request.user
            story.is_published = False
            story.save()
            form.save_m2m()
            messages.success(request, 'Ваша история отправлена на модерацию! Спасибо за вклад!')
            return redirect('home')
    else:
        form = StoryForm()

    return render(request, 'stories/story_form.html', {'form': form})


@login_required
def like_story(request, pk):
    story = get_object_or_404(Story, pk=pk, is_published=True)

    if story.likes.filter(id=request.user.id).exists():
        story.likes.remove(request.user)
        liked = False
    else:
        story.likes.add(request.user)
        liked = True

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'total_likes': story.total_likes()
        })

    return redirect('story_detail', pk=pk)