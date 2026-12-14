from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, SignupForm
from .models import Category, Product, ProductSize, Order, OrderItem


def product_list(request):
    products = Product.objects.select_related('category').prefetch_related('sizes')
    q = request.GET.get('q', '').strip()
    cat = request.GET.get('category', '')
    sort = request.GET.get('sort', 'new')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(color__icontains=q))
    if cat.isdigit():
        products = products.filter(category_id=cat)
    if request.GET.get('sale'):
        products = products.filter(sale_price__isnull=False)
    order = {'new': '-created', 'low': 'price', 'high': '-price'}.get(sort, '-created')
    page = Paginator(products.order_by(order), 9).get_page(request.GET.get('page'))
    return render(request, 'store/product_list.html', {
        'page': page, 'categories': Category.objects.all(), 'q': q, 'cat': cat, 'sort': sort,
        'sale': request.GET.get('sale', '')})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product, 'sizes': product.size_list()})


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk)
    size = request.POST.get('size', '')
    if not size:
        messages.error(request, 'Please select a size.')
        return redirect('product_detail', pk=pk)
    if Cart(request).add(product, size):
        messages.success(request, f'{product.name} (size {size}) added to cart.')
        return redirect('cart_detail')
    messages.error(request, 'That size is out of stock.')
    return redirect('product_detail', pk=pk)


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'store/cart.html', {'items': cart.items(), 'total': cart.total()})


@require_POST
def cart_update(request, pk, size):
    product = get_object_or_404(Product, pk=pk)
    try:
        qty = int(request.POST.get('quantity', 1))
    except ValueError:
        qty = 1
    Cart(request).set(product, size, qty)
    return redirect('cart_detail')


@require_POST
def cart_remove(request, pk, size):
    Cart(request).remove(get_object_or_404(Product, pk=pk), size)
    return redirect('cart_detail')


@login_required
def checkout(request):
    cart = Cart(request)
    if not cart.items():  # also prunes stale lines, so we never create an empty order
        return redirect('cart_detail')
    form = CheckoutForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            rows = cart.items()
            locked = []
            for r in rows:  # lock rows and re-check stock inside the transaction
                ps = ProductSize.objects.select_for_update().get(pk=r['sizeobj'].pk)
                if ps.stock < r['quantity']:
                    messages.error(request, f"Not enough stock for {r['product'].name} (size {r['size']}).")
                    return redirect('cart_detail')
                locked.append(ps)
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            for r, ps in zip(rows, locked):
                OrderItem.objects.create(order=order, product=r['product'], name=r['product'].name,
                                         size=r['size'], price=r['price'], quantity=r['quantity'])
                ps.stock -= r['quantity']
                ps.save()
        cart.clear()
        messages.success(request, 'Order placed successfully!')
        return redirect('order_detail', pk=order.pk)
    return render(request, 'store/checkout.html', {'form': form, 'items': cart.items(), 'total': cart.total()})


@login_required
def order_list(request):
    return render(request, 'store/order_list.html', {'orders': Order.objects.filter(user=request.user)})


@login_required
def order_detail(request, pk):
    return render(request, 'store/order_detail.html', {'order': get_object_or_404(Order, pk=pk, user=request.user)})


def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('product_list')
    return render(request, 'registration/signup.html', {'form': form})
