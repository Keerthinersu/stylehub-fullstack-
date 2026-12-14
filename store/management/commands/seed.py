from django.core.management.base import BaseCommand
from store.models import Category, Product, ProductSize

CLOTHES = ['S', 'M', 'L', 'XL']
DATA = {
    'Men': [('Classic White Shirt', 'White', 1299, None), ('Slim Fit Jeans', 'Blue', 1799, 1399),
            ('Cotton Polo T-Shirt', 'Navy', 899, None), ('Casual Hoodie', 'Grey', 1599, 1199)],
    'Women': [('Floral Summer Dress', 'Pink', 1899, 1499), ('High-Waist Trousers', 'Black', 1499, None),
              ('Linen Kurti', 'Mustard', 1199, None), ('Denim Jacket', 'Blue', 2199, 1799)],
    'Kids': [('Cartoon Print T-Shirt', 'Yellow', 499, None), ('Kids Joggers', 'Green', 699, 549)],
    'Accessories': [('Leather Belt', 'Brown', 799, None), ('Canvas Tote Bag', 'Beige', 599, 449)],
}


class Command(BaseCommand):
    help = 'Add sample clothing data'

    def handle(self, *args, **opts):
        for cat, items in DATA.items():
            c, _ = Category.objects.get_or_create(name=cat)
            for name, color, price, sale in items:
                p, made = Product.objects.get_or_create(category=c, name=name, defaults={
                    'color': color, 'price': price, 'sale_price': sale,
                    'description': f'{name} in {color}. Soft, comfortable fabric with a great fit.'})
                if made:
                    sizes = ['Free'] if cat == 'Accessories' else CLOTHES
                    for s in sizes:
                        ProductSize.objects.create(product=p, size=s, stock=10)
        self.stdout.write(self.style.SUCCESS('Sample clothing data added.'))
