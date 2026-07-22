from django.db import models
from django.contrib.auth.models import User


class City(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название города')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Город'
        verbose_name_plural = 'Города'


class University(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название вуза')
    city = models.ForeignKey(City, on_delete=models.CASCADE, verbose_name='Город')

    def __str__(self):
        return f"{self.name} ({self.city})"

    class Meta:
        verbose_name = 'Университет'
        verbose_name_plural = 'Университеты'


class Tag(models.Model):
    TAG_CHOICES = [
        # Баллы ЕГЭ
        ('высокий_балл', 'Высокий балл ЕГЭ (90+)'),
        ('средний_балл', 'Средний балл ЕГЭ (70-89)'),
        ('низкий_балл', 'Низкий балл ЕГЭ (<70)'),

        # Олимпиады
        ('всеросс', 'Всероссийская олимпиада'),
        ('сириус', 'Олимпиада Сириус'),
        ('высшая_проба', 'Высшая проба'),
        ('ломоносов', 'Ломоносов'),
        ('покори_воробьевы_горы', 'Покори Воробьевы горы'),
        ('большая_перемена', 'Большая перемена'),

        # Доп. достижения
        ('аттестат_с_отличием', 'Аттестат с отличием'),
        ('ГТО', 'ГТО'),
        ('волонтерство', 'Волонтерство'),
        ('спортивные_достижения', 'Спортивные достижения'),
        ('творческие_конкурсы', 'Творческие конкурсы'),

        # Особые случаи поступления
        ('целевой_договор', 'Целевой договор'),
        ('льготное_поступление', 'Льготное поступление'),
        ('творческий_конкурс', 'Творческий конкурс'),
        ('собеседование', 'Собеседование'),
        ('мотивационное_письмо', 'Мотивационное письмо'),

        # Финансы
        ('бюджет', 'Бюджет'),
        ('контракт', 'Контракт'),
        ('стипендия', 'Стипендия'),

        # Быт и жильё
        ('общежитие', 'Общежитие'),
        ('аренда_жилья', 'Аренда жилья'),

        # Город
        ('переезд_в_другой_город', 'Переезд в другой город'),

        # Учеба в вузе
        ('семестр_в_другом_вузе', 'Семестр в другом вузе'),
    ]

    name = models.CharField(max_length=50, choices=TAG_CHOICES, unique=True, verbose_name='Название тега')

    def __str__(self):
        return self.get_name_display()

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'


class StoryQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)

    def by_author(self, author):
        return self.filter(author=author)


class Story(models.Model):
    STUDY_FORM_CHOICES = [
        ('budget', 'Бюджет'),
        ('contract', 'Контракт'),
        ('target', 'Целевое'),
    ]

    objects = StoryQuerySet.as_manager()

    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    text = models.TextField(verbose_name='Текст истории')

    # Мета-информация
    university = models.ForeignKey(University, on_delete=models.CASCADE, verbose_name='Вуз')
    study_form = models.CharField(max_length=20, choices=STUDY_FORM_CHOICES, verbose_name='Форма обучения')
    admission_year = models.IntegerField(verbose_name='Год поступления')

    # Медиа-файлы (необязательные)
    photo = models.ImageField(upload_to='story_photos/', null=True, blank=True, verbose_name='Фото')
    document = models.FileField(upload_to='story_docs/', null=True, blank=True, verbose_name='Документ')

    # Теги
    tags = models.ManyToManyField(Tag, blank=True, verbose_name='Теги')

    # Лайки
    likes = models.ManyToManyField(User, related_name='story_likes', blank=True, verbose_name='Лайки')

    # Служебные поля
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    is_published = models.BooleanField(default=False, verbose_name='Опубликовано')
    is_anonymous = models.BooleanField(default=False, verbose_name='Анонимно')
    views = models.IntegerField(default=0, verbose_name='Просмотры')

    def total_likes(self):
        return self.likes.count()

    def is_liked_by(self, user):
        if not user.is_authenticated:
            return False
        return self.likes.filter(id=user.id).exists()

    def toggle_like(self, user):
        if self.likes.filter(id=user.id).exists():
            self.likes.remove(user)
            return False
        self.likes.add(user)
        return True

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'История'
        verbose_name_plural = 'Истории'
        ordering = ['-created_date']