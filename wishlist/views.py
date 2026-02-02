from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, View
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

from products.models import Product
from .models import Wishlist, WishlistItem
from .forms import WishlistItemForm, ShareWishlistForm
from cart import cart


@login_required
def wishlist_view(request):
    """Просмотр списка желаний"""
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    items = wishlist.items.select_related('product').all()

    context = {
        'wishlist': wishlist,
        'items': items,
        'total_price': wishlist.get_total_price(),
        'items_count': wishlist.get_items_count(),
    }
    return render(request, 'wishlist/wishlist.html', context)


@require_POST
@login_required
def add_to_wishlist(request):
    """Добавить товар в список желаний (AJAX)"""
    product_id = request.POST.get('product_id')

    if not product_id:
        return JsonResponse({'success': False, 'error': 'Не указан ID товара'})

    product = get_object_or_404(Product, id=product_id)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)

    # Проверяем, не добавлен ли уже товар
    if WishlistItem.objects.filter(wishlist=wishlist, product=product).exists():
        return JsonResponse({
            'success': False,
            'error': 'Этот товар уже в списке желаний'
        })

    # Добавляем товар
    wishlist.add_product(product)

    return JsonResponse({
        'success': True,
        'message': 'Товар добавлен в список желаний',
        'items_count': wishlist.get_items_count()
    })


@require_POST
@login_required
def remove_from_wishlist(request):
    """Удалить товар из списка желаний (AJAX)"""
    item_id = request.POST.get('item_id')

    if not item_id:
        return JsonResponse({'success': False, 'error': 'Не указан ID элемента'})

    item = get_object_or_404(WishlistItem, id=item_id, wishlist__user=request.user)
    wishlist = item.wishlist
    item.delete()

    # Обновляем время изменения списка
    wishlist.updated_at = timezone.now()
    wishlist.save()

    return JsonResponse({
        'success': True,
        'message': 'Товар удален из списка желаний',
        'items_count': wishlist.get_items_count()
    })


@login_required
def move_to_cart(request, item_id):
    """Переместить товар из списка желаний в корзину"""
    item = get_object_or_404(WishlistItem, id=item_id, wishlist__user=request.user)

    # Здесь предполагается, что у вас есть корзина с методом add_product
    # Если у вас другая реализация корзины, адаптируйте этот код

    # Пример для стандартной корзины:
    cart.add_product(item.product)

    # Удаляем из списка желаний
    item.delete()

    messages.success(request, f'Товар "{item.product.name}" перемещен в корзину')
    return redirect('wishlist:wishlist_view')


@login_required
def clear_wishlist(request):
    """Очистить весь список желаний"""
    wishlist = get_object_or_404(Wishlist, user=request.user)
    wishlist.clear()

    messages.success(request, 'Список желаний очищен')
    return redirect('wishlist:wishlist_view')


@login_required
def share_wishlist(request):
    """Поделиться списком желаний по email"""
    if request.method == 'POST':
        form = ShareWishlistForm(request.POST)
        if form.is_valid():
            wishlist = get_object_or_404(Wishlist, user=request.user)
            email = form.cleaned_data['email']
            custom_message = form.cleaned_data['message']

            # Формируем сообщение
            subject = f'{request.user.username} поделился списком желаний'
            message = render_to_string('wishlist/email/share_wishlist.html', {
                'wishlist': wishlist,
                'sender': request.user,
                'custom_message': custom_message,
                'site_url': settings.SITE_URL,
            })

            # Отправляем email
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
                html_message=message
            )

            messages.success(request, f'Список желаний отправлен на {email}')
            return redirect('wishlist:wishlist_view')
    else:
        form = ShareWishlistForm()

    return render(request, 'wishlist/share_wishlist.html', {'form': form})


class WishlistDetailView(DetailView):
    """Просмотр публичного списка желаний"""
    model = Wishlist
    template_name = 'wishlist/public_wishlist.html'
    context_object_name = 'wishlist'

    def get_object(self):
        # Можно добавить логику для публичных списков с уникальным URL
        # Пока просто показываем свой список
        return get_object_or_404(Wishlist, user=self.request.user)