from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Category, Product, ProductSize, Order


class ClothingShopTest(TestCase):
    def setUp(self):
        c = Category.objects.create(name='Men')
        self.p = Product.objects.create(category=c, name='Shirt', price=1000, sale_price=800)
        self.m = ProductSize.objects.create(product=self.p, size='M', stock=5)
        self.user = User.objects.create_user('amy', password='pass12345')

    def test_discount_percent(self):
        self.assertEqual(self.p.discount_percent(), 20)

    def test_size_required(self):
        self.client.post(reverse('cart_add', args=[self.p.pk]))
        self.assertEqual(self.client.session.get('cart', {}), {})

    def test_cart_limited_by_size_stock(self):
        self.client.post(reverse('cart_add', args=[self.p.pk]), {'size': 'M'})
        self.client.post(reverse('cart_update', args=[self.p.pk, 'M']), {'quantity': 99})
        self.assertEqual(self.client.session['cart'][f'{self.p.pk}:M'], 5)

    def test_checkout_uses_sale_price_and_reduces_stock(self):
        self.client.login(username='amy', password='pass12345')
        self.client.post(reverse('cart_add', args=[self.p.pk]), {'size': 'M'})
        self.client.post(reverse('cart_update', args=[self.p.pk, 'M']), {'quantity': 2})
        self.client.post(reverse('checkout'), {'full_name': 'Amy', 'address': 'Hyderabad', 'phone': '9999999999'})
        self.m.refresh_from_db()
        self.assertEqual(self.m.stock, 3)
        self.assertEqual(Order.objects.get().total(), 1600)

    def test_checkout_requires_login(self):
        self.assertEqual(self.client.get(reverse('checkout')).status_code, 302)


class CartEdgeCaseTest(TestCase):
    def setUp(self):
        c = Category.objects.create(name='Women')
        self.p = Product.objects.create(category=c, name='Kurta', price=500)
        self.m = ProductSize.objects.create(product=self.p, size='M', stock=3)
        self.user = User.objects.create_user('ben', password='pass12345')
        self.form = {'full_name': 'Ben', 'address': 'Hyderabad', 'phone': '9999999999'}

    def test_unknown_size_does_not_break_cart_page(self):
        self.client.post(reverse('cart_add', args=[self.p.pk]), {'size': 'M'})
        self.client.post(reverse('cart_update', args=[self.p.pk, 'a:b']), {'quantity': 1})
        self.assertEqual(self.client.get(reverse('cart_detail')).status_code, 200)
        self.assertEqual(list(self.client.session['cart']), [f'{self.p.pk}:M'])

    def test_sold_out_size_is_dropped_not_kept_at_zero(self):
        self.client.post(reverse('cart_add', args=[self.p.pk]), {'size': 'M'})
        self.m.stock = 0
        self.m.save()
        self.client.post(reverse('cart_update', args=[self.p.pk, 'M']), {'quantity': 2})
        self.assertEqual(self.client.session['cart'], {})

    def test_deleted_product_never_creates_empty_order(self):
        self.client.login(username='ben', password='pass12345')
        self.client.post(reverse('cart_add', args=[self.p.pk]), {'size': 'M'})
        self.p.delete()
        r = self.client.post(reverse('checkout'), self.form)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Order.objects.count(), 0)

    def test_browsing_does_not_create_session(self):
        self.client.get(reverse('product_list'))
        self.assertNotIn('sessionid', self.client.cookies)
