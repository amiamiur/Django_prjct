from django import template
from ..models import WishlistItem

register = template.Library()

@register.filter
def in_wishlist(product, user):
    """Проверяет, находится ли товар в избранном у пользователя"""
    if not user.is_authenticated:
        return False
    return WishlistItem.objects.filter(
        wishlist__user=user,
        product=product
    ).exists()