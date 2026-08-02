import os
import random
import uuid
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Avg

from .models import (
    CakeCategory, Cake, UserProfile, Order, OrderItem,
    CustomCakeOrder, Review, ContactMessage
)

# Utility to get session cart item count & total
def get_cart_data(session):
    cart = session.get('cart', {})
    total_items = sum(int(item.get('quantity', 1)) for item in cart.values())
    subtotal = 0.0
    for key, item in cart.items():
        price = float(item.get('price', 0))
        qty = int(item.get('quantity', 1))
        line_total = round(price * qty, 2)
        item['line_total'] = f"{line_total:.2f}"
        subtotal += line_total
    delivery = 0 if (subtotal > 500 or subtotal == 0) else 50
    grand_total = subtotal + delivery
    return {
        'cart': cart,
        'total_items': total_items,
        'subtotal': f"{subtotal:.2f}",
        'delivery': delivery,
        'grand_total': f"{grand_total:.2f}"
    }

# 1. Homepage
def homepage(request):
    categories = CakeCategory.objects.all()[:6]
    featured_cakes = Cake.objects.filter(is_featured=True, is_available=True)[:6]
    popular_cakes = Cake.objects.filter(is_popular=True, is_available=True)[:8]
    reviews = Review.objects.all().order_by('-created_at')[:4]
    
    context = {
        'categories': categories,
        'featured_cakes': featured_cakes,
        'popular_cakes': popular_cakes,
        'reviews': reviews,
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'index.html', context)

# 2. Product Catalog & Search
def product_catalog(request):
    cakes = Cake.objects.filter(is_available=True)
    categories = CakeCategory.objects.all()

    # Search filter
    q = request.GET.get('q', '').strip()
    if q:
        cakes = cakes.filter(Q(name__icontains=q) | Q(flavor__icontains=q) | Q(description__icontains=q))

    # Category filter
    selected_cat = request.GET.get('category', '').strip()
    if selected_cat:
        cakes = cakes.filter(category__slug=selected_cat)

    # Price filter
    max_price = request.GET.get('max_price')
    if max_price:
        try:
            cakes = cakes.filter(price__lte=float(max_price))
        except ValueError:
            pass

    # Sort filter
    sort = request.GET.get('sort', 'default')
    if sort == 'price_low':
        cakes = cakes.order_by('price')
    elif sort == 'price_high':
        cakes = cakes.order_by('-price')
    elif sort == 'rating':
        cakes = cakes.order_by('-rating')
    elif sort == 'popular':
        cakes = cakes.filter(is_popular=True)

    context = {
        'cakes': cakes,
        'categories': categories,
        'selected_category': selected_cat,
        'search_query': q,
        'sort': sort,
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'product.html', context)

# 3. Product Detail & Quick View API
def product_detail(request, cake_id):
    cake = get_object_or_404(Cake, id=cake_id)
    related_cakes = Cake.objects.filter(category=cake.category).exclude(id=cake.id)[:4]
    reviews = cake.cake_reviews.all().order_by('-created_at')
    
    context = {
        'cake': cake,
        'related_cakes': related_cakes,
        'reviews': reviews,
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'product_detail.html', context)

def quick_view_api(request, cake_id):
    cake = get_object_or_404(Cake, id=cake_id)
    return JsonResponse({
        'id': cake.id,
        'name': cake.name,
        'category': cake.category.name,
        'price': float(cake.price),
        'discount_price': float(cake.discount_price) if cake.discount_price else None,
        'flavor': cake.flavor,
        'weight': float(cake.weight_kg),
        'description': cake.description,
        'image': cake.image,
        'rating': float(cake.rating),
        'reviews_count': cake.reviews_count
    })

# 4. Special Category Pages (Mother's Special)
def mothers_special(request):
    category = CakeCategory.objects.filter(slug='mothers-special').first()
    cakes = Cake.objects.filter(category=category, is_available=True) if category else Cake.objects.all()[:6]
    
    context = {
        'category': category,
        'cakes': cakes,
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'mothers.html', context)

# 5. Interactive Custom Cake Builder
def cake_builder_view(request):
    if request.method == 'POST':
        tiers = int(request.POST.get('tiers', 1))
        flavor = request.POST.get('flavor', 'Vanilla')
        frosting = request.POST.get('frosting', 'Buttercream')
        toppings = request.POST.get('toppings', '')
        custom_message = request.POST.get('custom_message', '')
        delivery_date = request.POST.get('delivery_date', 'Tomorrow')
        contact_phone = request.POST.get('contact_phone', '')
        
        # Calculate price based on options
        base_price = 500
        tier_price = (tiers - 1) * 400
        price = base_price + tier_price + 150

        user = request.user if request.user.is_authenticated else None
        custom_order = CustomCakeOrder.objects.create(
            user=user,
            tiers=tiers,
            flavor=flavor,
            frosting=frosting,
            toppings=toppings,
            custom_message=custom_message,
            delivery_date=delivery_date,
            estimated_price=price,
            contact_phone=contact_phone
        )
        
        # Also add as item to cart
        cart = request.session.get('cart', {})
        item_key = f"custom_{custom_order.id}"
        cart[item_key] = {
            'id': item_key,
            'name': f"Custom {tiers}-Tier Cake ({flavor} & {frosting})",
            'price': str(price),
            'quantity': 1,
            'weight': f"{tiers} Tier(s)",
            'image': 'WhatsApp Image 2024-06-19 at 16.08.02_cd26aefe.jpg',
            'is_custom': True,
            'custom_id': custom_order.id
        }
        request.session['cart'] = cart
        request.session.modified = True
        
        messages.success(request, f"🎉 Custom Cake Order #{custom_order.id} added to your cart!")
        return redirect('cart')
        
    context = {
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'cake_builder.html', context)

# 6. Cart Management Views
def cart_view(request):
    context = {
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'cart.html', context)

def add_to_cart(request):
    if request.method == 'POST':
        cake_id = request.POST.get('cake_id')
        quantity = int(request.POST.get('quantity', 1))
        weight = request.POST.get('weight', '0.5 kg')
        cake_message = request.POST.get('cake_message', '').strip()
        delivery_date = request.POST.get('delivery_date', '')
        delivery_time = request.POST.get('delivery_time', '')
        is_eggless = request.POST.get('is_eggless') == 'true'
        buy_now = request.POST.get('buy_now') == 'true'
        
        cake = get_object_or_404(Cake, id=cake_id)
        cart = request.session.get('cart', {})
        
        base_unit_price = float(cake.discount_price if cake.discount_price else cake.price)
        
        # Price multiplier based on weight
        multiplier_map = {
            '0.5 kg': 1.0,
            '1.0 kg': 1.8,
            '1.5 kg': 2.6,
            '2.0 kg': 3.4
        }
        multiplier = multiplier_map.get(weight, 1.0)
        effective_price = round(base_unit_price * multiplier, 2)
        
        # Unique item key per weight/message combination
        item_key = f"{cake.id}_{weight.replace(' ', '')}"
        
        if item_key in cart:
            cart[item_key]['quantity'] += quantity
        else:
            cart[item_key] = {
                'id': cake.id,
                'name': cake.name,
                'price': str(effective_price),
                'quantity': quantity,
                'weight': weight,
                'cake_message': cake_message,
                'delivery_date': delivery_date,
                'delivery_time': delivery_time,
                'is_eggless': is_eggless,
                'image': cake.image
            }
        
        request.session['cart'] = cart
        request.session.modified = True
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': f"Added '{cake.name}' to cart!",
                'cart_data': get_cart_data(request.session)
            })
            
        messages.success(request, f"🍰 '{cake.name}' added to your shopping cart!")
        if buy_now:
            return redirect('payment_now')
        return redirect('cart')
        
    return redirect('product')

def update_cart(request):
    if request.method == 'POST':
        item_key = request.POST.get('item_id')
        action = request.POST.get('action') # 'increase', 'decrease', 'remove'
        
        cart = request.session.get('cart', {})
        if item_key in cart:
            if action == 'increase':
                cart[item_key]['quantity'] += 1
            elif action == 'decrease':
                cart[item_key]['quantity'] -= 1
                if cart[item_key]['quantity'] <= 0:
                    del cart[item_key]
            elif action == 'remove':
                del cart[item_key]
                
        request.session['cart'] = cart
        request.session.modified = True
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'cart_data': get_cart_data(request.session)
            })
            
    return redirect('cart')

def clear_cart(request):
    request.session['cart'] = {}
    request.session.modified = True
    messages.info(request, "Cart cleared.")
    return redirect('cart')

# 7. Checkout & Payment
def checkout_view(request):
    cart_data = get_cart_data(request.session)
    if cart_data['total_items'] == 0:
        messages.warning(request, "Your cart is empty. Please add cakes to proceed!")
        return redirect('product')
        
    if request.method == 'POST':
        full_name = request.POST.get('fullName', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('Address', '').strip()
        city = request.POST.get('City', '').strip()
        state = request.POST.get('State', '').strip()
        pincode = request.POST.get('Pincode', '').strip()
        payment_method = request.POST.get('payment_method', 'UPI / PhonePe / GPay')
        upi_transaction_id = request.POST.get('upi_transaction_id', '').strip()
        
        if not (full_name and email and address and city and pincode):
            messages.error(request, "Please fill in all required shipping fields!")
            return redirect('payment_now')
            
        razorpay_payment_id = request.POST.get('razorpay_payment_id', '').strip()
        
        # Determine payment & order verification status based on selected payment method
        if razorpay_payment_id:
            payment_status = f"Paid via Razorpay Online (ID: {razorpay_payment_id})"
            order_status = 'Baking in Oven'
        elif 'UPI' in payment_method or 'PhonePe' in payment_method or 'GPay' in payment_method:
            payment_status = 'Paid via Razorpay Online QR'
            order_status = 'Baking in Oven'
        elif 'Card' in payment_method:
            payment_status = 'Paid (Card)'
            order_status = 'Baking in Oven'
        else:
            payment_status = 'Unpaid (COD)'
            order_status = 'Pending'

        order_num = f"ORD-{random.randint(10000, 99999)}"
        user = request.user if request.user.is_authenticated else None
        
        # Build summary text
        summary_items = []
        for item in cart_data['cart'].values():
            summary_items.append(f"{item['quantity']}x {item['name']} ({item.get('weight', '1kg')})")
        cake_summary = ", ".join(summary_items)

        order_obj = Order.objects.create(
            order_id=order_num,
            user=user,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            state=state,
            pincode=pincode,
            total_amount=cart_data['grand_total'],
            payment_method=payment_method,
            payment_status=payment_status,
            order_status=order_status,
            cake_summary=cake_summary
        )

        # Order Items
        for item in cart_data['cart'].values():
            cake_ref = Cake.objects.filter(id=item.get('id')).first() if isinstance(item.get('id'), int) else None
            OrderItem.objects.create(
                order=order_obj,
                cake=cake_ref,
                cake_name=item['name'],
                price=item['price'],
                quantity=item['quantity'],
                weight_selected=item.get('weight', '0.5 kg')
            )
            
        # Clear Cart
        request.session['cart'] = {}
        request.session.modified = True
        
        messages.success(request, f"🎉 Payment Successful! Order #{order_num} has been placed.")
        return redirect('order_success', order_id=order_num)
        
    # Pre-fill profile details if logged in
    user_profile = None
    if request.user.is_authenticated:
        user_profile = getattr(request.user, 'profile', None)

    context = {
        'cart_data': cart_data,
        'user_profile': user_profile,
        'razorpay_key_id': 'rzp_test_TKc6ZszEqgNzRw'
    }
    return render(request, 'payment.html', context)

def order_success_view(request, order_id):
    order = get_object_or_404(Order, order_id=order_id)
    context = {
        'order': order,
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'sucess.html', context)

# 8. User Auth & Profile
def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # Try username or email match
        user_obj = User.objects.filter(Q(username=username_or_email) | Q(email=username_or_email)).first()
        if user_obj:
            user = authenticate(request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.first_name or user.username}! 🎂")
                return redirect('index')
        
        messages.error(request, "Invalid username/email or password. Please try again.")

    context = {
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'login.html', context)

def registration_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()

        if not username or not email or not password:
            messages.error(request, "All required fields must be filled out!")
            return render(request, 'registration.html', {'cart_data': get_cart_data(request.session)})

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, 'registration.html', {'cart_data': get_cart_data(request.session)})

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username is already taken. Choose another!")
            return render(request, 'registration.html', {'cart_data': get_cart_data(request.session)})

        if User.objects.filter(email=email).exists():
            messages.error(request, "An account with this email already exists!")
            return render(request, 'registration.html', {'cart_data': get_cart_data(request.session)})

        names = full_name.split(' ', 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ''

        new_user = User.objects.create_user(username, email, password, first_name=first_name, last_name=last_name)
        UserProfile.objects.create(user=new_user)
        
        # Log in automatically
        login(request, new_user)
        messages.success(request, "🎉 Registration successful! Welcome to SweetCraft Bakery family.")
        return redirect('index')

    context = {
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'registration.html', context)

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out safely. See you soon!")
    return redirect('index')

@login_required
def profile_view(request):
    user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('contact', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        state = request.POST.get('state', '').strip()
        pincode = request.POST.get('pincode', '').strip()
        birthday = request.POST.get('birthday', None)

        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.email = email
        request.user.save()

        user_profile.phone = phone
        user_profile.address = address
        user_profile.city = city
        user_profile.state = state
        user_profile.pincode = pincode
        if birthday:
            user_profile.birthday = birthday
        user_profile.save()

        messages.success(request, "Profile updated successfully!")
        return redirect('profile')

    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')

    context = {
        'profile': user_profile,
        'orders': user_orders,
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'profile.html', context)

# 9. About, Contact & Reviews Pages
def about_view(request):
    context = {
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'about.html', context)

def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('massage', '').strip() or request.POST.get('message', '').strip()

        ContactMessage.objects.create(name=name, email=email, subject=subject, message=message)
        messages.success(request, "💌 Thank you! Your message has been received. Our master bakers will contact you shortly.")
        return redirect('contact')

    context = {
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'contact.html', context)

def review_view(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to submit a review!")
            return redirect('login')

        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()

        Review.objects.create(user=request.user, rating=rating, comment=comment)
        messages.success(request, "⭐ Thank you for your review! We appreciate your feedback.")
        return redirect('review')

    all_reviews = Review.objects.all().order_by('-created_at')
    avg_rating = all_reviews.aggregate(Avg('rating'))['rating__avg'] or 4.9

    context = {
        'reviews': all_reviews,
        'avg_rating': round(avg_rating, 1),
        'total_reviews': all_reviews.count(),
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'review.html', context)

# 10. Admin Panel Dashboard & Full Management
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Superuser admin privileges required!")
        return redirect('index')

    cakes = Cake.objects.all().order_by('-id')
    categories = CakeCategory.objects.all()
    orders = Order.objects.all().order_by('-created_at')
    reviews = Review.objects.all().order_by('-created_at')
    messages_list = ContactMessage.objects.all().order_by('-created_at')
    
    total_orders = orders.count()
    total_revenue = sum(float(ord.total_amount) for ord in orders)
    active_cakes = cakes.filter(is_available=True).count()
    total_users = User.objects.count()

    context = {
        'cakes': cakes,
        'categories': categories,
        'orders': orders,
        'reviews': reviews,
        'messages_list': messages_list,
        'total_orders': total_orders,
        'total_revenue': round(total_revenue, 2),
        'active_cakes': active_cakes,
        'total_users': total_users,
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
def admin_add_cake(request):
    if not request.user.is_superuser:
        return redirect('index')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        category_id = request.POST.get('category')
        
        try:
            price = float(request.POST.get('price', 0))
        except (ValueError, TypeError):
            price = 0.0

        disc = request.POST.get('discount_price')
        try:
            discount_price = float(disc) if disc else None
        except (ValueError, TypeError):
            discount_price = None

        try:
            weight_kg = float(request.POST.get('weight_kg', 1.0))
        except (ValueError, TypeError):
            weight_kg = 1.0

        flavor = request.POST.get('flavor', 'Chocolate')
        description = request.POST.get('description', '')
        image = request.POST.get('image', 'belgian_chocolate_cake.png')
        is_featured = request.POST.get('is_featured') == 'on'
        is_popular = request.POST.get('is_popular') == 'on'

        # Process uploaded photo from user's device
        if 'image_file' in request.FILES and request.FILES['image_file']:
            uploaded_file = request.FILES['image_file']
            file_name = uploaded_file.name.replace(' ', '_')
            save_dir = os.path.join(settings.BASE_DIR, 'static', 'image')
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, file_name)
            with open(save_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            image = file_name

        category = get_object_or_404(CakeCategory, id=category_id)

        cake = Cake.objects.create(
            name=name,
            category=category,
            price=price,
            discount_price=discount_price,
            weight_kg=weight_kg,
            flavor=flavor,
            description=description,
            image=image,
            is_featured=is_featured,
            is_popular=is_popular,
            is_available=True
        )
        messages.success(request, f"🎉 Cake '{cake.name}' added successfully and is now LIVE on the website!")

    return redirect('admin_dashboard')

@login_required
def admin_edit_cake(request, cake_id):
    if not request.user.is_superuser:
        return redirect('index')

    cake = get_object_or_404(Cake, id=cake_id)
    if request.method == 'POST':
        cake.name = request.POST.get('name', cake.name).strip()
        category_id = request.POST.get('category')
        if category_id:
            cake.category = get_object_or_404(CakeCategory, id=category_id)
        
        try:
            cake.price = float(request.POST.get('price', cake.price))
        except (ValueError, TypeError):
            pass

        disc = request.POST.get('discount_price')
        try:
            cake.discount_price = float(disc) if disc else None
        except (ValueError, TypeError):
            cake.discount_price = None

        cake.flavor = request.POST.get('flavor', cake.flavor)
        cake.description = request.POST.get('description', cake.description)
        
        # Process uploaded photo from user's device if provided
        if 'image_file' in request.FILES and request.FILES['image_file']:
            uploaded_file = request.FILES['image_file']
            file_name = uploaded_file.name.replace(' ', '_')
            save_dir = os.path.join(settings.BASE_DIR, 'static', 'image')
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, file_name)
            with open(save_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            cake.image = file_name
        elif request.POST.get('image'):
            cake.image = request.POST.get('image')

        cake.is_featured = request.POST.get('is_featured') == 'on'
        cake.is_popular = request.POST.get('is_popular') == 'on'
        cake.is_available = request.POST.get('is_available') == 'on'
        cake.save()

        messages.success(request, f"✏️ Cake '{cake.name}' updated successfully!")

    return redirect('admin_dashboard')

@login_required
def admin_delete_cake(request, cake_id):
    if not request.user.is_superuser:
        return redirect('index')

    cake = get_object_or_404(Cake, id=cake_id)
    cake_name = cake.name
    cake.delete()
    messages.success(request, f"🗑️ Cake '{cake_name}' removed from database!")
    return redirect('admin_dashboard')

@login_required
def admin_add_category(request):
    if not request.user.is_superuser:
        return redirect('index')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        slug = request.POST.get('slug', '').strip() or name.lower().replace(' ', '-')
        description = request.POST.get('description', '').strip()
        image = request.POST.get('image', 'belgian_chocolate_cake.png').strip()

        if 'image_file' in request.FILES and request.FILES['image_file']:
            uploaded_file = request.FILES['image_file']
            file_name = uploaded_file.name.replace(' ', '_')
            save_dir = os.path.join(settings.BASE_DIR, 'static', 'image')
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, file_name)
            with open(save_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            image = file_name

        CakeCategory.objects.create(name=name, slug=slug, description=description, image=image)
        messages.success(request, f"📁 Category '{name}' created successfully!")

    return redirect('admin_dashboard')

@login_required
def admin_delete_category(request, cat_id):
    if not request.user.is_superuser:
        return redirect('index')

    cat = get_object_or_404(CakeCategory, id=cat_id)
    cat_name = cat.name
    cat.delete()
    messages.success(request, f"🗑️ Category '{cat_name}' deleted!")
    return redirect('admin_dashboard')

@login_required
def admin_update_order_status(request, order_id):
    if not request.user.is_superuser:
        return redirect('index')

    if request.method == 'POST':
        order_obj = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('order_status')
        if new_status:
            order_obj.order_status = new_status
            order_obj.save()
            messages.success(request, f"📦 Order #{order_obj.order_id} status updated to '{new_status}'!")

    return redirect('admin_dashboard')

# 11. EmailJS OTP Password Reset Flow
def forgot_password_view(request):
    if request.method == 'POST':
        email_or_username = request.POST.get('email_or_username', '').strip()
        user_obj = User.objects.filter(Q(email=email_or_username) | Q(username=email_or_username)).first()

        if not user_obj:
            messages.error(request, "No account found matching this email or username!")
            return redirect('forgot_password')

        # Generate 6-digit OTP
        otp_code = str(random.randint(100000, 999999))
        request.session['reset_otp'] = otp_code
        request.session['reset_user_id'] = user_obj.id

        context = {
            'user_obj': user_obj,
            'otp_code': otp_code,
            'email_service_id': 'service_sqxtsqt',
            'email_template_id': 'template_hd1nocr',
            'cart_data': get_cart_data(request.session)
        }
        return render(request, 'forgot_password.html', context)

    context = {
        'cart_data': get_cart_data(request.session)
    }
    return render(request, 'forgot_password.html', context)

def verify_otp_view(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '').strip()
        saved_otp = request.session.get('reset_otp')
        user_id = request.session.get('reset_user_id')
        new_password = request.POST.get('new_password', '').strip() or 'sanket9021'

        if entered_otp and entered_otp == saved_otp and user_id:
            user_obj = get_object_or_404(User, id=user_id)
            user_obj.set_password(new_password)
            user_obj.save()

            # Clear session keys
            del request.session['reset_otp']
            del request.session['reset_user_id']

            messages.success(request, f"🎉 Password reset successful for '{user_obj.username}'! You can now log in with password '{new_password}'.")
            return redirect('login')
        else:
            messages.error(request, "Invalid OTP code entered! Please check your email and try again.")
            return redirect('forgot_password')

    return redirect('forgot_password')

