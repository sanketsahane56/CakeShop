from django.contrib import admin
from .models import CakeCategory, Cake, UserProfile, Order, OrderItem, CustomCakeOrder, Review, ContactMessage

@admin.register(CakeCategory)
class CakeCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Cake)
class CakeAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'discount_price', 'rating', 'is_featured', 'is_popular', 'is_available')
    list_filter = ('category', 'is_featured', 'is_popular', 'is_available')
    search_fields = ('name', 'flavor', 'description')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'pincode')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'full_name', 'email', 'phone', 'total_amount', 'order_status', 'created_at')
    list_filter = ('order_status', 'payment_status', 'created_at')
    search_fields = ('order_id', 'full_name', 'email', 'phone')
    inlines = [OrderItemInline]

@admin.register(CustomCakeOrder)
class CustomCakeOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'tiers', 'flavor', 'frosting', 'estimated_price', 'created_at')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'cake', 'rating', 'created_at')
    list_filter = ('rating',)

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')