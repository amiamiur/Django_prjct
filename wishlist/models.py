from django.db import models
from django.conf import settings
from django.utils import timezone
from products.models import Product


class Wishlist(models.Model):
    """Модель списка желаний пользователя"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wishlist',
        verbose_name='Пользователь'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        verbose_name = 'Список желаний'
        verbose_name_plural = 'Списки желаний'
        ordering = ['-updated_at']

    def __str__(self):
        return f"Список желаний {self.user.username}"

    def add_product(self, product):
        """Добавить товар в список желаний"""
        WishlistItem.objects.get_or_create(wishlist=self, product=product)
        self.updated_at = timezone.now()
        self.save()

    def remove_product(self, product):
        """Удалить товар из списка желаний"""
        WishlistItem.objects.filter(wishlist=self, product=product).delete()
        self.updated_at = timezone.now()
        self.save()

    def clear(self):
        """Очистить список желаний"""
        self.items.all().delete()
        self.updated_at = timezone.now()
        self.save()

    def get_total_price(self):
        """Получить общую стоимость всех товаров в списке"""
        return sum(item.product.price for item in self.items.all())

    def get_items_count(self):
        """Получить количество товаров в списке"""
        return self.items.count()


class WishlistItem(models.Model):
    """Модель элемента списка желаний"""
    wishlist = models.ForeignKey(
        Wishlist,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Список желаний'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name='Товар'
    )
    added_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    notes = models.TextField(blank=True, verbose_name='Заметки')

    class Meta:
        verbose_name = 'Элемент списка желаний'
        verbose_name_plural = 'Элементы списка желаний'
        unique_together = ['wishlist', 'product']  # Один товар - один раз в списке
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.product.name} в списке {self.wishlist.user.username}"