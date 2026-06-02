from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Q, Count
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.core.paginator import Paginator
import uuid
import json

from .models import Category, Product, Profile, CartItem, WishlistItem, Order, OrderItem
from .forms import RegistrationForm, UserUpdateForm, ProfileUpdateForm, CheckoutForm, ProductForm
from django.contrib.auth.models import User

# --- Authentication Views ---
def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Account created successfully for {user.username}! You can now login.")
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'store/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'store/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')


# --- Catalog Views ---
def home_view(request):
    products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()

    # Search query
    q = request.GET.get('q', '').strip()
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))

    # Category filter
    category_slug = request.GET.get('category', '')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    # Sorting
    sort = request.GET.get('sort', '')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'rating':
        products = products.order_by('-rating')
    elif sort == 'newest':
        products = products.order_by('-created_at')

    # Pagination
    paginator = Paginator(products, 8) # 8 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get wishlist items for the logged-in user to show filled heart icons
    wishlisted_ids = []
    if request.user.is_authenticated:
        wishlisted_ids = WishlistItem.objects.filter(user=request.user).values_list('product_id', flat=True)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': category_slug,
        'selected_sort': sort,
        'query': q,
        'wishlisted_ids': wishlisted_ids,
    }
    return render(request, 'store/home.html', context)

def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = WishlistItem.objects.filter(user=request.user, product=product).exists()

    context = {
        'product': product,
        'related_products': related_products,
        'in_wishlist': in_wishlist,
    }
    return render(request, 'store/product_detail.html', context)


# --- Wishlist & Cart AJAX Views ---
@login_required
def wishlist_view(request):
    wishlist_items = WishlistItem.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/wishlist.html', {'wishlist_items': wishlist_items})

@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item = WishlistItem.objects.filter(user=request.user, product=product)
    
    if wishlist_item.exists():
        wishlist_item.delete()
        added = False
        message = "Removed from wishlist."
    else:
        WishlistItem.objects.create(user=request.user, product=product)
        added = True
        message = "Added to wishlist."

    return JsonResponse({'added': added, 'message': message})

@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    subtotal = sum(item.subtotal for item in cart_items)
    
    # Simple shipping fee logic
    shipping = 50.00 if subtotal > 0 and subtotal < 1000 else 0.00
    total = float(subtotal) + shipping

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
    }
    return render(request, 'store/cart.html', context)

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))

    if product.stock <= 0:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': "Sorry, this product is out of stock."})
        messages.error(request, "Sorry, this product is out of stock.")
        return redirect('product_detail', slug=product.slug)

    # Limit quantity to stock
    if quantity > product.stock:
        quantity = product.stock

    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    if created:
        cart_item.quantity = quantity
    else:
        cart_item.quantity += quantity
        if cart_item.quantity > product.stock:
            cart_item.quantity = product.stock
            
    cart_item.save()

    total_cart_count = CartItem.objects.filter(user=request.user).aggregate(total=Sum('quantity'))['total'] or 0

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True, 
            'message': f"Added {product.name} to cart.", 
            'cart_count': total_cart_count
        })

    messages.success(request, f"Added {product.name} to cart.")
    return redirect('cart')

@login_required
def update_cart_quantity(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
        action = request.POST.get('action')
        
        if action == 'increase':
            if cart_item.quantity < cart_item.product.stock:
                cart_item.quantity += 1
                cart_item.save()
            else:
                return JsonResponse({'success': False, 'message': 'Maximum available stock reached.'})
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                cart_item.delete()
                cart_item = None

        cart_items = CartItem.objects.filter(user=request.user)
        subtotal = sum(item.subtotal for item in cart_items)
        shipping = 50.00 if subtotal > 0 and subtotal < 1000 else 0.00
        total = float(subtotal) + shipping
        cart_count = sum(item.quantity for item in cart_items)

        return JsonResponse({
            'success': True,
            'item_quantity': cart_item.quantity if cart_item else 0,
            'item_subtotal': float(cart_item.subtotal) if cart_item else 0,
            'cart_subtotal': float(subtotal),
            'shipping': shipping,
            'cart_total': total,
            'cart_count': cart_count,
            'removed': cart_item is None
        })
    return JsonResponse({'success': False, 'message': 'Invalid Request'})

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f"Removed {name} from cart.")
    return redirect('cart')


# --- Checkout & Order Processing ---
@login_required
def checkout_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty. Please add items to checkout.")
        return redirect('cart')

    # Prefill from user profile if it exists
    profile = request.user.profile
    initial_data = {
        'shipping_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
        'shipping_email': request.user.email,
        'shipping_phone': profile.phone_number,
        'shipping_address': profile.address,
        'shipping_city': profile.city,
        'shipping_state': profile.state,
        'shipping_pincode': profile.pincode,
    }

    subtotal = sum(item.subtotal for item in cart_items)
    shipping = 50.00 if subtotal > 0 and subtotal < 1000 else 0.00
    total = float(subtotal) + shipping

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Double check stock
            for item in cart_items:
                if item.product.stock < item.quantity:
                    messages.error(request, f"Sorry, {item.product.name} only has {item.product.stock} items in stock. Please update your cart.")
                    return redirect('cart')

            # Create Order
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = total
            order.order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
            order.save()

            # Create Order Items and Decrement stock
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )
                # Decrement product stock
                item.product.stock -= item.quantity
                item.product.save()

            # Save shipping info back to user's profile for next time
            profile.phone_number = order.shipping_phone
            profile.address = order.shipping_address
            profile.city = order.shipping_city
            profile.state = order.shipping_state
            profile.pincode = order.shipping_pincode
            profile.save()

            # Clear cart
            cart_items.delete()
            
            return redirect('order_success', order_id=order.order_id)
    else:
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
    }
    return render(request, 'store/checkout.html', context)

@login_required
def order_success_view(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, 'store/order_success.html', {'order': order})


# --- User Dashboard ---
@login_required
def user_dashboard_view(request):
    user = request.user
    profile = user.profile
    orders = Order.objects.filter(user=user).order_by('-order_date')
    wishlist_items = WishlistItem.objects.filter(user=user).order_by('-created_at')

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=user)
        p_form = ProfileUpdateForm(request.POST, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Your profile has been updated!")
            return redirect('dashboard')
    else:
        u_form = UserUpdateForm(instance=user)
        p_form = ProfileUpdateForm(instance=profile)

    context = {
        'u_form': u_form,
        'p_form': p_form,
        'orders': orders,
        'wishlist_items': wishlist_items,
        'total_orders': orders.count(),
    }
    return render(request, 'store/dashboard.html', context)


# --- Custom Admin Dashboard View & Staff Actions ---
@user_passes_test(lambda u: u.is_staff)
def admin_dashboard_view(request):
    # Overall sales metrics
    total_revenue = Order.objects.exclude(status='Cancelled').aggregate(total=Sum('total_amount'))['total'] or 0.00
    total_orders = Order.objects.count()
    total_users = User.objects.filter(is_staff=False).count()
    total_products = Product.objects.count()

    # Product list with low-stock alerts
    products = Product.objects.all().order_by('stock')
    orders = Order.objects.all().order_by('-order_date')
    users = User.objects.filter(is_staff=False).order_by('-date_joined')
    categories = Category.objects.all()

    # Graph Data: Last 7 days revenue
    sales_by_day = Order.objects.exclude(status='Cancelled') \
        .annotate(date=TruncDate('order_date')) \
        .values('date') \
        .annotate(revenue=Sum('total_amount')) \
        .order_by('date')[:7]

    # Structure data for Chart.js
    chart_dates = []
    chart_revenues = []
    for item in sales_by_day:
        chart_dates.append(item['date'].strftime('%b %d'))
        chart_revenues.append(float(item['revenue']))

    context = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_products': total_products,
        'products': products,
        'orders': orders,
        'users': users,
        'categories': categories,
        'chart_dates_json': json.dumps(chart_dates),
        'chart_revenues_json': json.dumps(chart_revenues),
    }
    return render(request, 'store/admin_dashboard.html', context)

@user_passes_test(lambda u: u.is_staff)
def admin_add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product {product.name} has been added successfully!")
            return redirect('admin_dashboard')
    else:
        form = ProductForm()
    return render(request, 'store/admin_product_form.html', {'form': form, 'title': 'Add Product'})

@user_passes_test(lambda u: u.is_staff)
def admin_edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product {product.name} has been updated successfully!")
            return redirect('admin_dashboard')
    else:
        form = ProductForm(instance=product)
    return render(request, 'store/admin_product_form.html', {'form': form, 'title': 'Edit Product', 'product': product})

@user_passes_test(lambda u: u.is_staff)
def admin_delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    name = product.name
    product.delete()
    messages.success(request, f"Product {name} was deleted successfully!")
    return redirect('admin_dashboard')

@user_passes_test(lambda u: u.is_staff)
def admin_update_order_status(request, id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=id)
        status = request.POST.get('status')
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()
            messages.success(request, f"Order {order.order_id} status updated to {status}.")
        else:
            messages.error(request, "Invalid status choice.")
    return redirect('admin_dashboard')

@user_passes_test(lambda u: u.is_staff)
def admin_toggle_user_status(request, id):
    if request.method == 'POST':
        user = get_object_or_404(User, id=id)
        user.is_active = not user.is_active
        user.save()
        status_str = "activated" if user.is_active else "deactivated"
        messages.success(request, f"User {user.username} was successfully {status_str}.")
    return redirect('admin_dashboard')


# --- Static Views ---
def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # In a real app, send email or save message
        messages.success(request, f"Thank you {name}! Your message has been received. We will get back to you shortly.")
        return redirect('contact')
        
    return render(request, 'store/contact.html')

def about_view(request):
    return render(request, 'store/about.html')
