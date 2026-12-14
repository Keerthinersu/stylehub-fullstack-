from .models import ProductSize


class Cart:
    """Session cart: {"productId:size": quantity}"""

    def __init__(self, request):
        self.session = request.session
        # .get (not setdefault) so merely browsing doesn't create a session row
        self.data = self.session.get('cart', {})

    def _save(self):
        self.session['cart'] = self.data

    @staticmethod
    def _key(product, size):
        return f"{product.id}:{size}"

    def _stock(self, product, size):
        ps = ProductSize.objects.filter(product=product, size=size).first()
        return ps.stock if ps else 0

    def add(self, product, size, qty=1):
        stock = self._stock(product, size)
        if stock < 1:
            return False
        key = self._key(product, size)
        self.data[key] = min(self.data.get(key, 0) + qty, stock)
        self._save()
        return True

    def set(self, product, size, qty):
        stock = self._stock(product, size)
        if qty <= 0 or stock < 1:  # unknown size or sold out: drop the line
            return self.remove(product, size)
        self.data[self._key(product, size)] = min(qty, stock)
        self._save()

    def remove(self, product, size):
        self.data.pop(self._key(product, size), None)
        self._save()

    def clear(self):
        self.data = {}
        self._save()

    def items(self):
        """Resolve cart lines, dropping any that are stale (deleted product/size, bad key, qty < 1)."""
        rows, valid = [], {}
        for key, qty in self.data.items():
            pid, _, size = key.partition(':')
            ps = (ProductSize.objects.select_related('product')
                  .filter(product_id=pid, size=size).first()) if pid.isdigit() and qty > 0 else None
            if ps:
                price = ps.product.current_price()
                rows.append({'product': ps.product, 'size': size, 'sizeobj': ps,
                             'quantity': qty, 'price': price, 'subtotal': price * qty})
                valid[key] = qty
        if valid != self.data:
            self.data = valid
            self._save()
        return rows

    def total(self):
        return sum(r['subtotal'] for r in self.items())

    def count(self):
        return sum(self.data.values())
