# StyleHub - Clothing Store (Django)

A clothing e-commerce site built with Django, SQLite and Bootstrap.

## Features
- Clothing catalog with categories, colors, search, sorting, sale filter and pagination
- Size-wise stock (S, M, L, XL...) and sale prices with discount %
- Session-based cart per product and size (limited by size stock)
- User signup / login / logout
- Checkout with delivery details (cash on delivery)
- Row-locked stock check per size inside a database transaction; price paid saved at purchase time
- Order history and order detail pages
- Admin panel to manage products, orders and order status
- Automated tests (`python manage.py test`)

## Run locally
```
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed              # sample products
python manage.py createsuperuser   # for /admin
python manage.py runserver
```
Open http://127.0.0.1:8000

## Tech
Django, SQLite, Bootstrap 5, Pillow

## Screenshots
(add yours here)
