from django.apps import AppConfig
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Wishlist


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_wishlist(sender, instance, created, **kwargs):
    """Автоматически создаем список желаний при регистрации пользователя"""
    if created:
        Wishlist.objects.create(user=instance)

