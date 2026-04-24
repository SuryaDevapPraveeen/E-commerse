from .cart import Cart
from .models import Category


def shop_context(request):
    return {
        "categories": Category.objects.all(),
        "cart_count": len(Cart(request)),
    }
