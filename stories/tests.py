from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from comments.models import Comment
from .forms import StoryForm
from .models import City, Story, Tag, University


class StoriesTestMixin:
    def setUp(self):
        self.user = User.objects.create_user(username='author', password='pass12345')
        self.city = City.objects.create(name='Москва')
        self.university = University.objects.create(name='МГУ', city=self.city)
        self.tag = Tag.objects.create(name='бюджет')

    def create_story(self, title='История', is_published=True, **kwargs):
        defaults = dict(
            author=self.user,
            title=title,
            text='Текст истории',
            university=self.university,
            study_form='budget',
            admission_year=2023,
            is_published=is_published,
        )
        defaults.update(kwargs)
        return Story.objects.create(**defaults)


class ModelStrTests(StoriesTestMixin, TestCase):
    def test_city_str(self):
        self.assertEqual(str(self.city), 'Москва')

    def test_university_str(self):
        self.assertEqual(str(self.university), 'МГУ (Москва)')

    def test_tag_str_uses_display_name(self):
        self.assertEqual(str(self.tag), 'Бюджет')

    def test_story_str(self):
        story = self.create_story(title='Моя история')
        self.assertEqual(str(story), 'Моя история')

    def test_total_likes(self):
        story = self.create_story()
        self.assertEqual(story.total_likes(), 0)
        story.likes.add(self.user)
        self.assertEqual(story.total_likes(), 1)


class StoryFormTests(StoriesTestMixin, TestCase):
    def test_valid_form(self):
        form = StoryForm(data={
            'title': 'Заголовок',
            'text': 'Текст',
            'university': self.university.id,
            'study_form': 'budget',
            'admission_year': 2022,
            'tags': [self.tag.id],
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_missing_required_field(self):
        form = StoryForm(data={'title': 'Заголовок'})
        self.assertFalse(form.is_valid())
        self.assertIn('text', form.errors)
        self.assertIn('university', form.errors)


class HomeViewTests(StoriesTestMixin, TestCase):
    def test_only_published_stories_shown(self):
        published = self.create_story(title='Опубликовано', is_published=True)
        self.create_story(title='Черновик', is_published=False)
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        titles = [s.title for s in response.context['stories']]
        self.assertEqual(titles, [published.title])

    def test_search_query_filter(self):
        self.create_story(title='Python в вузе')
        self.create_story(title='Совсем другое')
        response = self.client.get(reverse('home'), {'q': 'Python'})
        titles = [s.title for s in response.context['stories']]
        self.assertEqual(titles, ['Python в вузе'])
        self.assertEqual(response.context['search_query'], 'Python')

    def test_university_filter(self):
        other_uni = University.objects.create(name='СПбГУ', city=self.city)
        match = self.create_story(title='МГУ история')
        self.create_story(title='Другая', university=other_uni)
        response = self.client.get(reverse('home'), {'university': self.university.id})
        titles = [s.title for s in response.context['stories']]
        self.assertEqual(titles, [match.title])
        self.assertEqual(response.context['selected_university'], str(self.university.id))

    def test_tag_filter(self):
        tagged = self.create_story(title='С тегом')
        tagged.tags.add(self.tag)
        self.create_story(title='Без тега')
        response = self.client.get(reverse('home'), {'tag': self.tag.id})
        titles = [s.title for s in response.context['stories']]
        self.assertEqual(titles, [tagged.title])

    def test_year_filter(self):
        self.create_story(title='2020', admission_year=2020)
        self.create_story(title='2021', admission_year=2021)
        response = self.client.get(reverse('home'), {'year': 2020})
        titles = [s.title for s in response.context['stories']]
        self.assertEqual(titles, ['2020'])


class StoryDetailViewTests(StoriesTestMixin, TestCase):
    def test_unpublished_returns_404(self):
        story = self.create_story(is_published=False)
        response = self.client.get(reverse('story_detail', args=[story.pk]))
        self.assertEqual(response.status_code, 404)

    def test_view_count_increments(self):
        story = self.create_story()
        self.client.get(reverse('story_detail', args=[story.pk]))
        story.refresh_from_db()
        self.assertEqual(story.views, 1)

    def test_comments_and_user_liked_context(self):
        story = self.create_story()
        Comment.objects.create(story=story, author=self.user, text='Привет')
        story.likes.add(self.user)
        self.client.login(username='author', password='pass12345')
        response = self.client.get(reverse('story_detail', args=[story.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['comments']), list(story.comments.all()))
        self.assertTrue(response.context['user_liked'])

    def test_anonymous_user_not_liked(self):
        story = self.create_story()
        response = self.client.get(reverse('story_detail', args=[story.pk]))
        self.assertFalse(response.context['user_liked'])


class AddCommentViewTests(StoriesTestMixin, TestCase):
    def test_requires_login(self):
        story = self.create_story()
        response = self.client.post(reverse('add_comment', args=[story.pk]), {'text': 'Хай'})
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
        self.assertEqual(story.comments.count(), 0)

    def test_creates_comment(self):
        story = self.create_story()
        self.client.login(username='author', password='pass12345')
        response = self.client.post(reverse('add_comment', args=[story.pk]), {'text': 'Отличная история'})
        self.assertRedirects(response, reverse('story_detail', args=[story.pk]))
        self.assertEqual(story.comments.count(), 1)
        self.assertEqual(story.comments.first().text, 'Отличная история')

    def test_empty_text_ignored(self):
        story = self.create_story()
        self.client.login(username='author', password='pass12345')
        self.client.post(reverse('add_comment', args=[story.pk]), {'text': '   '})
        self.assertEqual(story.comments.count(), 0)


class AddStoryViewTests(StoriesTestMixin, TestCase):
    def test_requires_login(self):
        response = self.client.get(reverse('add_story'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_get_renders_form(self):
        self.client.login(username='author', password='pass12345')
        response = self.client.get(reverse('add_story'))
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.context['form'], StoryForm)

    def test_post_creates_unpublished_story(self):
        self.client.login(username='author', password='pass12345')
        response = self.client.post(reverse('add_story'), {
            'title': 'Новая история',
            'text': 'Как я поступил',
            'university': self.university.id,
            'study_form': 'budget',
            'admission_year': 2023,
            'tags': [self.tag.id],
        })
        self.assertRedirects(response, reverse('home'))
        story = Story.objects.get(title='Новая история')
        self.assertEqual(story.author, self.user)
        self.assertFalse(story.is_published)
        self.assertEqual(list(story.tags.all()), [self.tag])

    def test_post_invalid_does_not_create(self):
        self.client.login(username='author', password='pass12345')
        response = self.client.post(reverse('add_story'), {'title': 'Без текста'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Story.objects.count(), 0)


class LikeStoryViewTests(StoriesTestMixin, TestCase):
    def test_requires_login(self):
        story = self.create_story()
        response = self.client.get(reverse('like_story', args=[story.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_like_then_unlike_redirects(self):
        story = self.create_story()
        self.client.login(username='author', password='pass12345')
        url = reverse('like_story', args=[story.pk])

        self.client.get(url)
        self.assertTrue(story.likes.filter(id=self.user.id).exists())

        self.client.get(url)
        self.assertFalse(story.likes.filter(id=self.user.id).exists())

    def test_ajax_returns_json(self):
        story = self.create_story()
        self.client.login(username='author', password='pass12345')
        response = self.client.get(
            reverse('like_story', args=[story.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['liked'])
        self.assertEqual(data['total_likes'], 1)
