from django.contrib import admin
from .models import Category, Product, ProductSize, Order, OrderItem


class ProductSizeInline(admin.TabularInline):
    model = ProductSize
    extra = 3


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'sale_price', 'total_stock')
    list_filter = ('category',)
    search_fields = ('name',)
    inlines = [ProductSizeInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'name', 'size', 'price', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'created')
    list_filter = ('status',)
    list_editable = ('status',)
    inlines = [OrderItemInline]


admin.site.register(Category)
