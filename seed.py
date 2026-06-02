import os
import django

# Setup Django configuration environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopease.settings')
django.setup()

from django.contrib.auth.models import User
from store.models import Category, Product

def seed_db():
    print("Starting database seeding...")

    # 1. Create admin user if it does not exist
    if not User.objects.filter(username='admin').exists():
        admin_user = User.objects.create_superuser('admin', 'admin@shopease.domain', 'adminpassword123')
        admin_user.first_name = "ShopEase"
        admin_user.last_name = "Admin"
        admin_user.save()
        print("Superuser account created: Username='admin', Password='adminpassword123'")
    else:
        print("Superuser 'admin' already exists.")

    # 2. Create standard test user if it does not exist
    if not User.objects.filter(username='demo_customer').exists():
        demo_user = User.objects.create_user('demo_customer', 'demo@customer.domain', 'demopassword123')
        demo_user.first_name = "Jane"
        demo_user.last_name = "Doe"
        demo_user.save()
        print("Demo customer account created: Username='demo_customer', Password='demopassword123'")
    else:
        print("Demo customer 'demo_customer' already exists.")

    # 3. Create Categories
    categories = [
        {'name': 'Consumer Electronics', 'slug': 'electronics'},
        {'name': 'Apparel & Fashion', 'slug': 'fashion'},
        {'name': 'Home & Kitchen', 'slug': 'home-kitchen'},
        {'name': 'Books', 'slug': 'books'},
        {'name': 'Fitness & Sports', 'slug': 'sports'},
    ]

    cat_objs = {}
    for cat in categories:
        obj, created = Category.objects.get_or_create(name=cat['name'], slug=cat['slug'])
        cat_objs[cat['slug']] = obj
        if created:
            print(f"Category created: {cat['name']}")

    # 4. Create Products
    products = [
        # Electronics
        {
            'name': 'Smart Wireless Earbuds',
            'slug': 'smart-wireless-earbuds',
            'category': cat_objs['electronics'],
            'description': 'True wireless earbuds with active noise cancellation, deep bass output, touch controls, and up to 36 hours of battery life with charging case.',
            'price': 59.99,
            'stock': 45,
            'rating': 4.70,
            'specifications': "Brand: SoundWave\nColor: Onyx Black\nConnectivity: Bluetooth 5.3\nWaterproof: IPX7 Rated"
        },
        {
            'name': 'UltraThin Gaming Laptop',
            'slug': 'ultrathin-gaming-laptop',
            'category': cat_objs['electronics'],
            'description': 'Powerful thin gaming notebook equipped with high refresh rate screen, 16GB dual-channel DDR5 RAM, and high performance graphics for seamless gameplay.',
            'price': 1299.99,
            'stock': 12,
            'rating': 4.90,
            'specifications': "Brand: RazerBlade\nScreen Size: 15.6 inch 165Hz QHD\nCPU: AMD Ryzen 7 7840HS\nGPU: NVIDIA GeForce RTX 4060\nStorage: 1TB NVMe PCIe SSD"
        },
        {
            'name': 'Active Fitness Smartwatch',
            'slug': 'active-fitness-smartwatch',
            'category': cat_objs['electronics'],
            'description': 'Track your heart rate, sleep cycles, steps, and sports activities with this waterproof smart watch. Syncs easily with iOS and Android devices.',
            'price': 89.99,
            'stock': 30,
            'rating': 4.45,
            'specifications': "Brand: FitPulse\nScreen Size: 1.4 inch AMOLED\nBattery Life: Up to 10 days\nGPS: Built-in Tracking"
        },
        
        # Fashion
        {
            'name': 'Vintage Denim Jacket',
            'slug': 'vintage-denim-jacket',
            'category': cat_objs['fashion'],
            'description': 'Classic structured heavy-cotton denim jacket featuring button-closure cuffs, chest pockets, and comfortable relaxed fit for timeless style.',
            'price': 79.99,
            'stock': 25,
            'rating': 4.60,
            'specifications': "Brand: RetroStyles\nMaterial: 100% Organic Denim Cotton\nColor: Stonewash Indigo\nFit: Regular Fit"
        },
        {
            'name': 'Premium Leather Sneakers',
            'slug': 'premium-leather-sneakers',
            'category': cat_objs['fashion'],
            'description': 'Minimalist low-top sneakers constructed with top-grain white leather, supportive memory foam insoles, and vulcanized rubber outer soles.',
            'price': 110.00,
            'stock': 18,
            'rating': 4.80,
            'specifications': "Brand: UrbanFeet\nMaterial: Genuine Calfskin Leather\nColor: Off-White / Cream\nSole: Non-slip Rubber"
        },

        # Home & Kitchen
        {
            'name': 'Ceramic Coffee Mug Set',
            'slug': 'ceramic-coffee-mug-set',
            'category': cat_objs['home-kitchen'],
            'description': 'Set of 4 beautifully textured ceramic mugs. Heat-retaining thick walls, large ergonomic loop handle, microwave and dishwasher safe.',
            'price': 34.99,
            'stock': 35,
            'rating': 4.55,
            'specifications': "Brand: MugCraft\nCapacity: 12 oz (350ml)\nMaterial: Stoneware Ceramic\nQuantity: 4 Mugs per set"
        },
        {
            'name': 'High-Speed Professional Blender',
            'slug': 'high-speed-blender',
            'category': cat_objs['home-kitchen'],
            'description': '1200-watt motor blender capable of crushing ice, blending frozen fruits, making smoothies, and preparing hot soups with variable speed dial controls.',
            'price': 125.00,
            'stock': 15,
            'rating': 4.65,
            'specifications': "Brand: Vortex\nPower: 1200 Watts\nJar Capacity: 64 oz BPA-Free Tritan\nSpeed Settings: 10 Speeds + Pulse"
        },

        # Books
        {
            'name': 'Designing Clean Architecture',
            'slug': 'designing-clean-architecture',
            'category': cat_objs['books'],
            'description': 'A comprehensive handbook outlining system architecture principles, decoupling patterns, unit testing strategies, and SOLID OOP designs.',
            'price': 45.00,
            'stock': 80,
            'rating': 4.95,
            'specifications': "Author: Dr. Robert Martin\nPublisher: TechBooks Press\nFormat: Paperback\nPages: 450 pages"
        },

        # Sports
        {
            'name': 'Non-Slip Eco Yoga Mat',
            'slug': 'non-slip-eco-yoga-mat',
            'category': cat_objs['sports'],
            'description': 'Dual-layer textured yoga mat providing optimal cushion support, slip resistance, and eco-friendly TPE materials for intense workouts.',
            'price': 29.99,
            'stock': 40,
            'rating': 4.75,
            'specifications': "Brand: ZenActive\nDimensions: 72 x 24 inches\nThickness: 6 mm cushioning\nMaterial: Non-toxic TPE"
        }
    ]

    for p in products:
        obj, created = Product.objects.get_or_create(
            slug=p['slug'],
            defaults={
                'name': p['name'],
                'category': p['category'],
                'description': p['description'],
                'price': p['price'],
                'stock': p['stock'],
                'rating': p['rating'],
                'specifications': p['specifications']
            }
        )
        if created:
            print(f"Product created: {p['name']}")
        else:
            # Update stock in case it ran already
            obj.stock = p['stock']
            obj.save()

    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_db()
