from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from stories.models import City, Story, University
from .models import Profile


class ProfileModelTests(TestCase):
    def test_profile_created_via_signal(self):
        user = User.objects.create_user(username='newbie', password='pass12345')
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_profile_str(self):
        user = User.objects.create_user(username='alice', password='pass12345')
        self.assertEqual(str(user.profile), 'alice Profile')

    def test_save_user_saves_profile(self):
        user = User.objects.create_user(username='bob', password='pass12345')
        user.profile.school = 'Школа №1'
        user.save()
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.school, 'Школа №1')


class RegisterViewTests(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)

    def test_post_creates_user_and_logs_in(self):
        response = self.client.post(reverse('register'), {
            'username': 'freshuser',
            'password1': 'ComplexPass123',
            'password2': 'ComplexPass123',
        })
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(User.objects.filter(username='freshuser').exists())
        self.assertEqual(int(self.client.session['_auth_user_id']),
                         User.objects.get(username='freshuser').id)

    def test_post_invalid_does_not_create(self):
        response = self.client.post(reverse('register'), {
            'username': 'freshuser',
            'password1': 'ComplexPass123',
            'password2': 'mismatch',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='freshuser').exists())


class ProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='author', password='pass12345')
        self.city = City.objects.create(name='Москва')
        self.university = University.objects.create(name='МГУ', city=self.city)

    def _story(self, is_published):
        return Story.objects.create(
            author=self.user, title='T', text='X', university=self.university,
            study_form='budget', admission_year=2023, is_published=is_published,
        )

    def test_requires_login(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_splits_published_and_pending(self):
        self._story(True)
        self._story(False)
        self.client.login(username='author', password='pass12345')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['user_stories'].count(), 2)
        self.assertEqual(response.context['published_stories'].count(), 1)
        self.assertEqual(response.context['pending_stories'].count(), 1)


class EditProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='author', password='pass12345')

    def test_requires_login(self):
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_get_renders_page(self):
        self.client.login(username='author', password='pass12345')
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)

    def test_post_updates_profile(self):
        self.client.login(username='author', password='pass12345')
        response = self.client.post(reverse('edit_profile'), {
            'school': 'Гимназия №5',
            'graduation_year': '2020',
            'bio': 'Люблю математику',
            'is_profile_hidden': 'on',
        })
        self.assertRedirects(response, reverse('profile'))
        profile = self.user.profile
        profile.refresh_from_db()
        self.assertEqual(profile.school, 'Гимназия №5')
        self.assertEqual(profile.graduation_year, 2020)
        self.assertEqual(profile.bio, 'Люблю математику')
        self.assertTrue(profile.is_profile_hidden)

    def test_post_without_graduation_year(self):
        self.client.login(username='author', password='pass12345')
        self.client.post(reverse('edit_profile'), {
            'school': 'Школа',
            'graduation_year': '',
            'bio': '',
        })
        profile = self.user.profile
        profile.refresh_from_db()
        self.assertIsNone(profile.graduation_year)
        self.assertFalse(profile.is_profile_hidden)


class UserProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='author', password='pass12345')
        self.city = City.objects.create(name='Москва')
        self.university = University.objects.create(name='МГУ', city=self.city)

    def test_existing_user_shows_published_only(self):
        Story.objects.create(
            author=self.user, title='Pub', text='X', university=self.university,
            study_form='budget', admission_year=2023, is_published=True,
        )
        Story.objects.create(
            author=self.user, title='Draft', text='X', university=self.university,
            study_form='budget', admission_year=2023, is_published=False,
        )
        response = self.client.get(reverse('user_profile', args=[self.user.username]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['profile_user'], self.user)
        self.assertEqual(response.context['user_stories'].count(), 1)

    def test_unknown_user_returns_404(self):
        response = self.client.get(reverse('user_profile', args=['ghost']))
        self.assertEqual(response.status_code, 404)
