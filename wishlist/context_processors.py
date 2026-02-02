from .models import Wishlist


def wishlist_context(request):
    context = {}

    if request.user.is_authenticated:
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        context['wishlist_items_count'] = wishlist.get_items_count()
    else:
        context['wishlist_items_count'] = 0

    return context