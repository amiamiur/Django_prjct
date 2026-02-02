from django.urls import path
from . import views

app_name = 'wishlist'

urlpatterns = [
    # Основные страницы
    path('', views.wishlist_view, name='wishlist_view'),
    path('share/', views.share_wishlist, name='share_wishlist'),
    path('clear/', views.clear_wishlist, name='clear_wishlist'),

    # действия
    path('add/', views.add_to_wishlist, name='add_to_wishlist'),
    path('remove/', views.remove_from_wishlist, name='remove_from_wishlist'),

    # Действия с элементами
    path('move-to-cart/<int:item_id>/', views.move_to_cart, name='move_to_cart'),
]