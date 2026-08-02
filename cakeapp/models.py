from django.db import models
from django.contrib.auth.models import User

class CakeCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    image = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        verbose_name_plural = 'Cake Categories'

    def __str__(self):
        return self.name

class Cake(models.Model):
    name = models.CharField(max_length=150)
    category = models.ForeignKey(CakeCategory, on_delete=models.CASCADE, related_name='cakes')
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    weight_kg = models.DecimalField(max_digits=4, decimal_places=2, default=0.5)
    flavor = models.CharField(max_length=100, default='Chocolate')
    description = models.TextField()
    image = models.CharField(max_length=255, default='WhatsApp Image 2024-06-19 at 16.08.02_cd26aefe.jpg')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.8)
    reviews_count = models.IntegerField(default=12)
    is_featured = models.BooleanField(default=False)
    is_popular = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def discount_amount(self):
        if self.discount_price:
            return round(self.price - self.discount_price, 2)
        return 0.0

    @property
    def effective_price(self):
        return self.discount_price if self.discount_price else self.price

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=50, blank=True, null=True)
    state = models.CharField(max_length=50, blank=True, null=True)
    pincode = models.CharField(max_length=10, blank=True, null=True)
    birthday = models.DateField(blank=True, null=True)
    avatar = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Baking', 'Baking in Oven'),
        ('Out for Delivery', 'Out for Delivery'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )
    order_id = models.CharField(max_length=20, unique=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    pincode = models.CharField(max_length=10)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, default='UPI / Online')
    payment_status = models.CharField(max_length=20, default='Paid')
    order_status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Pending')
    cake_summary = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.order_id} - {self.full_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    cake = models.ForeignKey(Cake, on_delete=models.SET_NULL, null=True)
    cake_name = models.CharField(max_length=150)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    weight_selected = models.CharField(max_length=20, default='0.5 kg')

    def __str__(self):
        return f"{self.quantity}x {self.cake_name}"

class CustomCakeOrder(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    tiers = models.IntegerField(default=1)
    flavor = models.CharField(max_length=50)
    frosting = models.CharField(max_length=50)
    toppings = models.CharField(max_length=200, blank=True, null=True)
    custom_message = models.CharField(max_length=100, blank=True, null=True)
    delivery_date = models.CharField(max_length=50, blank=True, null=True)
    estimated_price = models.DecimalField(max_digits=8, decimal_places=2)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Custom Cake #{self.id} ({self.flavor})"

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    cake = models.ForeignKey(Cake, on_delete=models.CASCADE, related_name='cake_reviews', null=True, blank=True)
    rating = models.IntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.user.username} ({self.rating} stars)"

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name}: {self.subject}"