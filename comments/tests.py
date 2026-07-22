from django.contrib.auth.models import User
from django.test import TestCase

from stories.models import City, Story, University
from .models import Comment


class CommentModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='author', password='pass12345')
        self.city = City.objects.create(name='Москва')
        self.university = University.objects.create(name='МГУ', city=self.city)
        self.story = Story.objects.create(
            author=self.user, title='Моя история', text='Текст',
            university=self.university, study_form='budget', admission_year=2023,
            is_published=True,
        )

    def test_str(self):
        comment = Comment.objects.create(story=self.story, author=self.user, text='Хай')
        self.assertEqual(str(comment), 'Комментарий от author к "Моя история"')

    def test_default_ordering_by_created_date(self):
        first = Comment.objects.create(story=self.story, author=self.user, text='Первый')
        second = Comment.objects.create(story=self.story, author=self.user, text='Второй')
        self.assertEqual(list(self.story.comments.all()), [first, second])
