from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .cart import Cart
from .forms import CartAddProductForm, OrderCreateForm
from .models import Category, Order, OrderItem, Product


def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)
    query = request.GET.get("q")
    sort = request.GET.get("sort", "")
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query)).distinct()
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    if sort == "price_asc":
        products = products.order_by("price")
    elif sort == "price_desc":
        products = products.order_by("-price")
    elif sort == "newest":
        products = products.order_by("-created")
    paginator = Paginator(products, 12)
    page = request.GET.get("page")
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)
    form = CartAddProductForm()
    return render(
        request,
        "shop/home.html",
        {
            "category": category,
            "categories": categories,
            "products": products,
            "form": form,
            "query": query or "",
            "sort": sort,
        },
    )


def product_detail(request, id, slug):
    product = get_object_or_404(Product, id=id, slug=slug, available=True)
    related_products = Product.objects.filter(category=product.category, available=True).exclude(id=product.id)[:4]
    cart_product_form = CartAddProductForm()
    return render(
        request,
        "shop/product_detail.html",
        {
            "product": product,
            "cart_product_form": cart_product_form,
            "related_products": related_products,
        },
    )


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("shop:product_list")
    else:
        form = UserCreationForm()
    return render(request, "shop/register.html", {"form": form})


def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, available=True)
    form = CartAddProductForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        # Check stock availability
        current_quantity = cart.cart.get(str(product.id), {}).get('quantity', 0)
        if cd['override']:
            new_quantity = cd['quantity']
        else:
            new_quantity = current_quantity + cd['quantity']

        if new_quantity > product.stock:
            messages.error(request, f"Only {product.stock} items available in stock.")
            return redirect("shop:product_detail", id=product.id, slug=product.slug)

        cart.add(product=product, quantity=cd["quantity"], override_quantity=cd["override"])

        # Send real-time cart update if user is authenticated
        if request.user.is_authenticated:
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'cart_{request.user.id}',
                {
                    'type': 'cart_update',
                    'cart_data': {
                        'item_count': len(cart),
                        'total_price': str(cart.get_total_price()),
                        'last_updated': str(product.name)
                    }
                }
            )

    return redirect("shop:cart_detail")


def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect("shop:cart_detail")


def cart_detail(request):
    cart = Cart(request)
    for item in cart:
        item["update_quantity_form"] = CartAddProductForm(
            initial={"quantity": item["quantity"], "override": True}
        )
    return render(request, "shop/cart_detail.html", {"cart": cart})


def order_create(request):
    cart = Cart(request)
    if len(cart) == 0:
        return redirect("shop:product_list")

    # Check stock availability for all items
    for item in cart:
        if item['quantity'] > item['product'].stock:
            messages.error(request, f"Insufficient stock for {item['product'].name}. Only {item['product'].stock} available.")
            return redirect("shop:cart_detail")

    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.save()
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    price=item["price"],
                    quantity=item["quantity"],
                )
            cart.clear()

            # Send real-time order notification
            if request.user.is_authenticated:
                from channels.layers import get_channel_layer
                from asgiref.sync import async_to_sync
                channel_layer = get_channel_layer()
                async_to_sync(channel_layer.group_send)(
                    f'notifications_{request.user.id}',
                    {
                        'type': 'order_update',
                        'order_data': {
                            'id': order.id,
                            'status': 'confirmed',
                            'total': str(order.get_total_cost()),
                            'created': order.created.isoformat(),
                        }
                    }
                )

            if order.payment_method == "ONLINE":
                return redirect("shop:payment_process", order_id=order.id)

            messages.success(request, f"Order #{order.id} has been placed successfully!")
            return render(request, "shop/order/created.html", {"order": order})
    else:
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
                "email": request.user.email,
            }
        form = OrderCreateForm(initial=initial_data)
    return render(request, "shop/order/create.html", {"cart": cart, "form": form})


def payment_process(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if order.payment_method != "ONLINE":
        return redirect("shop:order_detail", order_id=order.id)

    if request.method == "POST":
        order.mark_as_paid()
        messages.success(request, f"Payment completed for order #{order.id}.")
        return render(request, "shop/order/created.html", {"order": order, "payment_completed": True})

    return render(request, "shop/order/payment.html", {"order": order})


def order_history(request):
    if not request.user.is_authenticated:
        return redirect("shop:login")
    orders = Order.objects.filter(user=request.user)
    return render(request, "shop/order/history.html", {"orders": orders})


def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "shop/order/detail.html", {"order": order})
