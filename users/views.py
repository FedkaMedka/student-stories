from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from stories.models import Story
from .models import Profile


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html', {'form': form})


@login_required
def profile(request):
    user_stories = Story.objects.filter(author=request.user).order_by('-created_date')
    published_stories = user_stories.filter(is_published=True)
    pending_stories = user_stories.filter(is_published=False)

    return render(request, 'users/profile.html', {
        'user_stories': user_stories,
        'published_stories': published_stories,
        'pending_stories': pending_stories,
    })


@login_required
def edit_profile(request):
    if request.method == 'POST':
        school = request.POST.get('school', '')
        graduation_year = request.POST.get('graduation_year', '')
        bio = request.POST.get('bio', '')
        is_profile_hidden = request.POST.get('is_profile_hidden') == 'on'

        profile = request.user.profile
        profile.school = school
        if graduation_year:
            try:
                profile.graduation_year = int(graduation_year)
            except (TypeError, ValueError):
                messages.error(request, 'Год выпуска должен быть числом.')
                return render(request, 'users/edit_profile.html')
        else:
            profile.graduation_year = None
        profile.bio = bio
        profile.is_profile_hidden = is_profile_hidden
        profile.save()

        messages.success(request, 'Профиль успешно обновлен!')
        return redirect('profile')

    return render(request, 'users/edit_profile.html')


def user_profile(request, username):
    user = get_object_or_404(User, username=username)
    user_stories = Story.objects.filter(author=user, is_published=True).order_by('-created_date')

    return render(request, 'users/user_profile.html', {
        'profile_user': user,
        'user_stories': user_stories,
    })
