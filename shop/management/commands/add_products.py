from django.core.management.base import BaseCommand, CommandError
from shop.models import Category, Product
import json

class Command(BaseCommand):
    help = 'Add products to the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            help='JSON file containing product data',
        )
        parser.add_argument(
            '--interactive',
            action='store_true',
            help='Add products interactively',
        )

    def handle(self, *args, **options):
        if options['file']:
            self.add_from_file(options['file'])
        elif options['interactive']:
            self.add_interactive()
        else:
            self.add_sample_products()

    def add_sample_products(self):
        """Add some sample products"""
        self.stdout.write('Adding sample products...')

        # Get or create categories
        electronics, _ = Category.objects.get_or_create(
            name="Electronics",
            defaults={'slug': 'electronics'}
        )
        gadgets, _ = Category.objects.get_or_create(
            name="Gadgets",
            defaults={'slug': 'gadgets'}
        )
        accessories, _ = Category.objects.get_or_create(
            name="Accessories",
            defaults={'slug': 'accessories'}
        )

        # Sample products
        products = [
            {
                "name": "Gaming Mouse",
                "slug": "gaming-mouse",
                "description": "High-precision gaming mouse with RGB lighting and programmable buttons.",
                "price": 89.99,
                "stock": 45,
                "category": electronics,
            },
            {
                "name": "Wireless Earbuds",
                "slug": "wireless-earbuds",
                "description": "Premium wireless earbuds with active noise cancellation and long battery life.",
                "price": 159.99,
                "stock": 30,
                "category": electronics,
            },
            {
                "name": "Smart Home Hub",
                "slug": "smart-home-hub",
                "description": "Central hub for controlling all your smart home devices with voice commands.",
                "price": 129.99,
                "stock": 25,
                "category": gadgets,
            },
            {
                "name": "Laptop Stand",
                "slug": "laptop-stand",
                "description": "Ergonomic laptop stand with adjustable height and cooling vents.",
                "price": 39.99,
                "stock": 80,
                "category": accessories,
            },
            {
                "name": "Portable Charger 20000mAh",
                "slug": "portable-charger-20000mah",
                "description": "High-capacity portable charger with fast charging and multiple USB ports.",
                "price": 69.99,
                "stock": 60,
                "category": gadgets,
            },
            {
                "name": "Screen Protector",
                "slug": "screen-protector",
                "description": "Tempered glass screen protector with bubble-free installation.",
                "price": 19.99,
                "stock": 150,
                "category": accessories,
            },
            {
                "name": "Mechanical Keyboard",
                "slug": "mechanical-keyboard",
                "description": "RGB mechanical keyboard with blue switches and customizable keys.",
                "price": 149.99,
                "stock": 20,
                "category": electronics,
            },
            {
                "name": "Fitness Tracker",
                "slug": "fitness-tracker",
                "description": "Advanced fitness tracker with heart rate monitoring and GPS.",
                "price": 199.99,
                "stock": 35,
                "category": gadgets,
            },
        ]

        created_count = 0
        for product_data in products:
            product, created = Product.objects.get_or_create(
                slug=product_data['slug'],
                defaults=product_data
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully added {created_count} new products')
        )

    def add_from_file(self, file_path):
        """Add products from JSON file"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)

            categories = {cat.name: cat for cat in Category.objects.all()}

            created_count = 0
            for product_data in data.get('products', []):
                category_name = product_data.pop('category')
                if category_name not in categories:
                    self.stdout.write(
                        self.style.WARNING(f'Category "{category_name}" not found, skipping product')
                    )
                    continue

                product_data['category'] = categories[category_name]
                product, created = Product.objects.get_or_create(
                    slug=product_data['slug'],
                    defaults=product_data
                )
                if created:
                    created_count += 1

            self.stdout.write(
                self.style.SUCCESS(f'Successfully added {created_count} products from file')
            )

        except FileNotFoundError:
            raise CommandError(f'File "{file_path}" not found')
        except json.JSONDecodeError:
            raise CommandError(f'Invalid JSON in file "{file_path}"')

    def add_interactive(self):
        """Add products interactively"""
        self.stdout.write('Interactive product addition (Ctrl+C to exit)')

        categories = Category.objects.all()
        if not categories:
            self.stdout.write(
                self.style.ERROR('No categories found. Please create categories first.')
            )
            return

        self.stdout.write('Available categories:')
        for i, cat in enumerate(categories, 1):
            self.stdout.write(f'{i}. {cat.name}')

        while True:
            try:
                name = input('Product name: ').strip()
                if not name:
                    continue

                # Category selection
                while True:
                    try:
                        cat_choice = int(input('Category number: '))
                        if 1 <= cat_choice <= len(categories):
                            category = categories[cat_choice - 1]
                            break
                        else:
                            self.stdout.write('Invalid category number')
                    except ValueError:
                        self.stdout.write('Please enter a number')

                description = input('Description: ').strip()
                price = float(input('Price: '))
                stock = int(input('Stock: '))

                # Generate slug
                slug = name.lower().replace(' ', '-').replace('_', '-')

                product, created = Product.objects.get_or_create(
                    slug=slug,
                    defaults={
                        'name': name,
                        'description': description,
                        'price': price,
                        'stock': stock,
                        'category': category,
                    }
                )

                if created:
                    self.stdout.write(
                        self.style.SUCCESS(f'Product "{name}" added successfully')
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(f'Product "{name}" already exists')
                    )

                if input('Add another product? (y/n): ').lower() != 'y':
                    break

            except KeyboardInterrupt:
                self.stdout.write('\nExiting...')
                break
            except ValueError as e:
                self.stdout.write(self.style.ERROR(f'Invalid input: {e}'))