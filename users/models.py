from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # Школа - необязательное поле
    school = models.CharField(max_length=100, blank=True, verbose_name='Школа')
    graduation_year = models.IntegerField(null=True, blank=True, verbose_name='Год выпуска из школы')
    bio = models.TextField(max_length=500, blank=True, verbose_name='О себе')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='Аватар')
    # Скрытие профиля вместо анонимности
    is_profile_hidden = models.BooleanField(default=False, verbose_name='Скрыть профиль')

    def __str__(self):
        return f"{self.user.username} Profile"

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()
