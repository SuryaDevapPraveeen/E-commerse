from django.core.management.base import BaseCommand
from shop.models import Category, Product

class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **options):
        # Create categories
        electronics = Category.objects.create(name="Electronics", slug="electronics")
        gadgets = Category.objects.create(name="Gadgets", slug="gadgets")
        accessories = Category.objects.create(name="Accessories", slug="accessories")

        # Create products
        products_data = [
            {
                "name": "Wireless Headphones",
                "slug": "wireless-headphones",
                "description": "High-quality wireless headphones with noise cancellation.",
                "price": 199.99,
                "stock": 50,
                "category": electronics,
            },
            {
                "name": "Smart Watch",
                "slug": "smart-watch",
                "description": "Feature-rich smartwatch with health monitoring.",
                "price": 299.99,
                "stock": 30,
                "category": gadgets,
            },
            {
                "name": "Bluetooth Speaker",
                "slug": "bluetooth-speaker",
                "description": "Portable Bluetooth speaker with excellent sound quality.",
                "price": 79.99,
                "stock": 75,
                "category": electronics,
            },
            {
                "name": "Phone Case",
                "slug": "phone-case",
                "description": "Protective phone case with stylish design.",
                "price": 24.99,
                "stock": 100,
                "category": accessories,
            },
            {
                "name": "Power Bank",
                "slug": "power-bank",
                "description": "High-capacity power bank for charging devices on the go.",
                "price": 49.99,
                "stock": 60,
                "category": gadgets,
            },
            {
                "name": "USB Cable",
                "slug": "usb-cable",
                "description": "Durable USB charging cable compatible with multiple devices.",
                "price": 14.99,
                "stock": 200,
                "category": accessories,
            },
        ]

        for product_data in products_data:
            Product.objects.create(**product_data)

        self.stdout.write(
            self.style.SUCCESS('Successfully populated database with sample data')
        )