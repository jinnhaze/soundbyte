
from django.contrib import admin
from .models import Headphone, ProductImage, CartItem,Order,OrderItem

# 1. Define how the gallery images appear inside the Headphone page
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 5  # Gives 5 empty slots for multiple image uploads

# 2. Register Headphone ONCE with both list settings and inlines
@admin.register(Headphone)
class HeadphoneAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'price', 'is_available')
    inlines = [ProductImageInline]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity', 'added_at')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'full_name',
        'email',
        'total_amount',
        'city',
        'zip_code',
        'created_at',
    )

    list_filter = ('created_at', 'city')
    search_fields = ('full_name', 'email', 'user__username')
    ordering = ('-created_at',)
    inlines = [OrderItemInline]




