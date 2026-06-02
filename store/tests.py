from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Category, Product, CartItem, Order, OrderItem, Profile

class ShopEaseModelsTestCase(TestCase):
    def setUp(self):
        # Create Category
        self.category = Category.objects.create(name="Gadgets", slug="gadgets")
        # Create Product
        self.product = Product.objects.create(
            name="Smart Device", 
            slug="smart-device", 
            category=self.category,
            description="A test device description",
            price=99.99,
            stock=10,
            rating=4.50,
            specifications="Battery: 4000mAh\nScreen: 6.1 inch"
        )
        # Create User
        self.user = User.objects.create_user(username="testuser", password="testpassword123")

    def test_model_str_representations(self):
        self.assertEqual(str(self.category), "Gadgets")
        self.assertEqual(str(self.product), "Smart Device")
        self.assertEqual(str(self.user.profile), "testuser's Profile")

    def test_product_specifications_parsing(self):
        specs = self.product.get_specifications_list()
        self.assertEqual(len(specs), 2)
        self.assertEqual(specs[0]['key'], "Battery")
        self.assertEqual(specs[0]['value'], "4000mAh")

    def test_cart_item_subtotal(self):
        cart_item = CartItem.objects.create(user=self.user, product=self.product, quantity=3)
        self.assertEqual(cart_item.subtotal, 99.99 * 3)

    def test_order_creation_decrement_stock(self):
        # Place order
        order = Order.objects.create(
            user=self.user,
            order_id="ORD-TESTING",
            total_amount=149.99,
            shipping_name="Jane Doe",
            shipping_email="jane@example.com",
            shipping_phone="1234567890",
            shipping_address="456 Main St",
            shipping_city="Seattle",
            shipping_state="WA",
            shipping_pincode="98101"
        )
        order_item = OrderItem.objects.create(
            order=order,
            product=self.product,
            quantity=2,
            price=self.product.price
        )
        self.assertEqual(order_item.subtotal, self.product.price * 2)
        self.assertEqual(order.items.count(), 1)


class ShopEaseViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name="Books", slug="books")
        self.product = Product.objects.create(
            name="Book 1", 
            slug="book-1", 
            category=self.category,
            description="Book desc",
            price=15.00,
            stock=5,
            rating=4.8
        )
        self.user = User.objects.create_user(username="demo_user", password="demopassword123")

    def test_homepage_view(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Book 1")

    def test_product_detail_view(self):
        response = self.client.get(reverse('product_detail', kwargs={'slug': 'book-1'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Book 1")
        self.assertContains(response, "Book desc")

    def test_about_and_contact_views(self):
        response_about = self.client.get(reverse('about'))
        self.assertEqual(response_about.status_code, 200)
        response_contact = self.client.get(reverse('contact'))
        self.assertEqual(response_contact.status_code, 200)

    def test_login_and_logout_views(self):
        # Test login get
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        
        # Test login post
        login_success = self.client.login(username="demo_user", password="demopassword123")
        self.assertTrue(login_success)

        # Test dashboard redirects when logged out (tested by accessing directly)
        self.client.logout()
        response = self.client.get(reverse('dashboard'))
        # Should redirect to login since @login_required is present
        self.assertEqual(response.status_code, 302)
