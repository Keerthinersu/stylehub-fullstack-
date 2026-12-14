from django.conf import settings
from django.db import models

SIZES = ['XS', 'S', 'M', 'L', 'XL', 'XXL', 'Free']


class Category(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=50, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    sale_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True,
                                     help_text="Leave empty if not on sale")
    image = models.ImageField(upload_to='products/', blank=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def current_price(self):
        return self.sale_price if self.sale_price else self.price

    def discount_percent(self):
        if self.sale_price and self.price:
            return round((1 - float(self.sale_price) / float(self.price)) * 100)
        return 0

    def size_list(self):
        return sorted(self.sizes.all(), key=lambda s: SIZES.index(s.size))

    def total_stock(self):
        return sum(s.stock for s in self.sizes.all())


class ProductSize(models.Model):
    product = models.ForeignKey(Product, related_name='sizes', on_delete=models.CASCADE)
    size = models.CharField(max_length=5, choices=[(s, s) for s in SIZES])
    stock = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('product', 'size')

    def __str__(self):
        return f"{self.product.name} - {self.size}"


class Order(models.Model):
    STATUS = [('Pending', 'Pending'), ('Shipped', 'Shipped'), ('Delivered', 'Delivered'), ('Cancelled', 'Cancelled')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def total(self):
        return sum(i.subtotal() for i in self.items.all())

    def __str__(self):
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=200)
    size = models.CharField(max_length=5)
    price = models.DecimalField(max_digits=8, decimal_places=2)  # price paid at purchase time
    quantity = models.PositiveIntegerField()

    def subtotal(self):
        return self.price * self.quantity
