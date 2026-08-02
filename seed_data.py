import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cakeshop.settings')
django.setup()

from django.contrib.auth.models import User
from cakeapp.models import CakeCategory, Cake, Review, UserProfile, Order, OrderItem

def run_seed():
    print("Seeding CakeShop Database...")
    
    # 1. Create Admin & Demo User
    admin_user, _ = User.objects.get_or_create(
        username='sanketsahane56',
        defaults={'email': 'sanketsahane56@gmail.com', 'is_staff': True, 'is_superuser': True}
    )
    admin_user.set_password('sanket9021')
    admin_user.is_staff = True
    admin_user.is_superuser = True
    admin_user.email = 'sanketsahane56@gmail.com'
    admin_user.save()
    print("Updated superuser: sanketsahane56 / sanket9021")

    demo_user, created = User.objects.get_or_create(
        username='demouser',
        defaults={'email': 'demo@cakeshop.com', 'first_name': 'Aarav', 'last_name': 'Sharma'}
    )
    if created:
        demo_user.set_password('demo123')
        demo_user.save()
        UserProfile.objects.create(
            user=demo_user,
            phone='+91 9876543210',
            address='Flat 402, Sunshine Heights, MG Road',
            city='Pune',
            state='Maharashtra',
            pincode='411001',
            birthday='1998-08-15'
        )
        print("Created Demo User: demouser / demo123")

    # 2. Categories
    categories_data = [
        {'name': 'Special Cakes', 'slug': 'special-cakes', 'description': 'Exclusive artisanal chef creations & seasonal specials', 'image': 'belgian_chocolate_cake.png'},
        {'name': "Mother's Special", 'slug': 'mothers-special', 'description': 'Handcrafted with love for extraordinary moms', 'image': 'red_velvet_cake.png'},
        {'name': 'Birthday Cakes', 'slug': 'birthday-extravaganza', 'description': 'Festive cakes that bring joy to every birthday', 'image': 'mango_vanilla_cake.png'},
        {'name': 'Anniversary Special', 'slug': 'anniversary-special', 'description': 'Romantic multi-layer cakes for anniversaries', 'image': 'red_velvet_cake.png'},
        {'name': 'Decadent Chocolate', 'slug': 'decadent-chocolate', 'description': 'Rich Belgian dark chocolate & truffle delights', 'image': 'belgian_chocolate_cake.png'},
        {'name': 'Fruit & Vanilla', 'slug': 'fruit-vanilla-delights', 'description': 'Fresh berry, mango & vanilla bean creations', 'image': 'mango_vanilla_cake.png'},
        {'name': 'Cupcakes & Jars', 'slug': 'cupcakes-jars', 'description': 'Mini jar cakes and decorative gourmet cupcakes', 'image': 'mango_vanilla_cake.png'},
        {'name': 'Cheesecakes', 'slug': 'cheesecakes-pastries', 'description': 'Creamy artisan cheesecakes and delicate tarts', 'image': 'blueberry_cheesecake.png'},
        {'name': 'Wedding Tiers', 'slug': 'wedding-luxury', 'description': 'Luxury multi-tier wedding cakes', 'image': '1717514183992-01.jpeg.jpg'},
    ]

    cat_map = {}
    for item in categories_data:
        cat, _ = CakeCategory.objects.get_or_create(
            slug=item['slug'],
            defaults={'name': item['name'], 'description': item['description'], 'image': item['image']}
        )
        cat.image = item['image']
        cat.save()
        cat_map[item['slug']] = cat

    # 3. Cakes
    cakes_data = [
        {
            'name': 'Royal Velvet Mother Supreme',
            'cat': 'mothers-special',
            'price': 899.00,
            'discount': 749.00,
            'weight': 1.0,
            'flavor': 'Red Velvet & Cream Cheese',
            'description': 'Rich red velvet cake layers filled with silky smooth cream cheese frosting and decorated with handcrafted edible sugar flowers. Express your love with sweetness.',
            'image': 'red_velvet_cake.png',
            'rating': 4.9,
            'reviews_count': 28,
            'featured': True,
            'popular': True
        },
        {
            'name': 'Belgian Dark Chocolate Truffle',
            'cat': 'decadent-chocolate',
            'price': 999.00,
            'discount': 849.00,
            'weight': 1.0,
            'flavor': 'Belgian Dark Chocolate',
            'description': 'Indulgent 70% dark Belgian chocolate ganache layered over moist chocolate sponge cake, topped with artisanal chocolate curls and cocoa dust.',
            'image': 'belgian_chocolate_cake.png',
            'rating': 5.0,
            'reviews_count': 45,
            'featured': True,
            'popular': True
        },
        {
            'name': 'Golden Mango Vanilla Bliss',
            'cat': 'fruit-vanilla-delights',
            'price': 799.00,
            'discount': 699.00,
            'weight': 0.5,
            'flavor': 'Alphonso Mango & Madagascar Vanilla',
            'description': 'Fresh Alphonso mango pulp infused with French vanilla whip cream and delicate sponge layers. Refreshing, aromatic, and heavenly.',
            'image': 'mango_vanilla_cake.png',
            'rating': 4.8,
            'reviews_count': 19,
            'featured': True,
            'popular': False
        },
        {
            'name': 'Strawberry Rose Petal Celebration',
            'cat': 'birthday-extravaganza',
            'price': 850.00,
            'discount': 720.00,
            'weight': 1.0,
            'flavor': 'Wild Strawberry & Rose',
            'description': 'Lush strawberry compote sandwiched between airy chiffon layers, iced with pastel pink buttercream and organic edible rose petals.',
            'image': 'red_velvet_cake.png',
            'rating': 4.7,
            'reviews_count': 32,
            'featured': False,
            'popular': True
        },
        {
            'name': 'Grand Tiered Wedding Fantasy',
            'cat': 'wedding-luxury',
            'price': 3499.00,
            'discount': 2999.00,
            'weight': 3.0,
            'flavor': 'Vanilla Almond & Salted Caramel',
            'description': 'A stunning 3-tiered showstopper decorated with gold leaf accents, pearl frosting beads, and custom monogramming.',
            'image': '1717514183992-01.jpeg.jpg',
            'rating': 5.0,
            'reviews_count': 14,
            'featured': True,
            'popular': True
        },
        {
            'name': 'Classic New York Blueberry Cheesecake',
            'cat': 'cheesecakes-pastries',
            'price': 1199.00,
            'discount': 999.00,
            'weight': 1.0,
            'flavor': 'Blueberry Cheesecake',
            'description': 'Authentic baked New York style cheesecake with a graham cracker crust, topped with sweet wild blueberry glaze.',
            'image': 'blueberry_cheesecake.png',
            'rating': 4.9,
            'reviews_count': 38,
            'featured': False,
            'popular': True
        },
        {
            'name': 'Nutella Ferrero Rocher Overload',
            'cat': 'decadent-chocolate',
            'price': 1250.00,
            'discount': 1099.00,
            'weight': 1.5,
            'flavor': 'Nutella & Hazelnut Crunch',
            'description': 'Creamy Nutella frosting loaded with crushed Ferrero Rocher chocolates, toasted hazelnuts, and dark chocolate drip glaze.',
            'image': 'belgian_chocolate_cake.png',
            'rating': 4.9,
            'reviews_count': 51,
            'featured': True,
            'popular': True
        },
        {
            'name': 'Mother Gold Floral Chiffon',
            'cat': 'mothers-special',
            'price': 950.00,
            'discount': 820.00,
            'weight': 1.0,
            'flavor': 'Butterscotch & Caramel',
            'description': 'Crunchy butterscotch praline with velvety caramel cream frosting, beautifully packaged in an artisan giftbox.',
            'image': 'red_velvet_cake.png',
            'rating': 4.8,
            'reviews_count': 22,
            'featured': False,
            'popular': True
        },
        {
            'name': 'Rainbow Confetti Birthday Magic',
            'cat': 'birthday-extravaganza',
            'price': 799.00,
            'discount': 699.00,
            'weight': 1.0,
            'flavor': 'Funfetti Vanilla Bean',
            'description': 'Vibrant colorful rainbow layers inside, vanilla frosting outside with colorful sprinkles and party candles included.',
            'image': 'mango_vanilla_cake.png',
            'rating': 4.6,
            'reviews_count': 16,
            'featured': False,
            'popular': False
        },
        {
            'name': 'Black Forest Gateau Supreme',
            'cat': 'decadent-chocolate',
            'price': 750.00,
            'discount': 650.00,
            'weight': 1.0,
            'flavor': 'Dark Chocolate & Red Cherry',
            'description': 'Classic German Black Forest cake loaded with dark chocolate shavings, maraschino cherries, and fresh whipped cream.',
            'image': 'belgian_chocolate_cake.png',
            'rating': 4.8,
            'reviews_count': 30,
            'featured': True,
            'popular': True
        },
        {
            'name': 'Pineapple Paradise Cream Cake',
            'cat': 'fruit-vanilla-delights',
            'price': 650.00,
            'discount': 550.00,
            'weight': 0.5,
            'flavor': 'Fresh Pineapple & Vanilla',
            'description': 'Juicy canned pineapple chunks layered inside light vanilla sponge, topped with candied cherries and pineapple slices.',
            'image': 'mango_vanilla_cake.png',
            'rating': 4.7,
            'reviews_count': 25,
            'featured': False,
            'popular': True
        },
        {
            'name': 'Lotus Biscoff Cream Cheesecake',
            'cat': 'cheesecakes-pastries',
            'price': 1299.00,
            'discount': 1149.00,
            'weight': 1.0,
            'flavor': 'Lotus Biscoff & Speculoos',
            'description': 'Rich Belgian Speculoos cookie crust topped with spiced caramel Biscoff spread and whipped cheesecake cream.',
            'image': 'blueberry_cheesecake.png',
            'rating': 4.9,
            'reviews_count': 42,
            'featured': True,
            'popular': True
        },
        {
            'name': 'Choco Lava Explosion Special',
            'cat': 'decadent-chocolate',
            'price': 899.00,
            'discount': 799.00,
            'weight': 1.0,
            'flavor': 'Molten Belgian Chocolate',
            'description': 'Hot molten chocolate center enclosed inside chocolate cake sponge. Serve warm for a heavenly oozing experience!',
            'image': 'belgian_chocolate_cake.png',
            'rating': 5.0,
            'reviews_count': 60,
            'featured': True,
            'popular': True
        }
    ]

    for item in cakes_data:
        c, _ = Cake.objects.get_or_create(
            name=item['name'],
            defaults={
                'category': cat_map[item['cat']],
                'price': item['price'],
                'discount_price': item['discount'],
                'weight_kg': item['weight'],
                'flavor': item['flavor'],
                'description': item['description'],
                'image': item['image'],
                'rating': item['rating'],
                'reviews_count': item['reviews_count'],
                'is_featured': item['featured'],
                'is_popular': item['popular'],
                'is_available': True
            }
        )
        c.image = item['image']
        c.save()

    # 4. Sample Reviews
    sample_cake = Cake.objects.first()
    if sample_cake and Review.objects.count() == 0:
        Review.objects.create(
            user=demo_user,
            cake=sample_cake,
            rating=5,
            comment="The cake was fresh, incredibly moist, and delivered right on time! My mom absolutely loved the presentation. 10/10!"
        )
        Review.objects.create(
            user=admin_user,
            cake=sample_cake,
            rating=5,
            comment="Unmatched quality and heavenly chocolate flavor. The custom icing message was written so neatly!"
        )
        print("Created sample reviews.")

    # 5. Sample Order
    if sample_cake and Order.objects.count() == 0:
        ord_obj = Order.objects.create(
            order_id='ORD-98421',
            user=demo_user,
            full_name='Aarav Sharma',
            email='demo@cakeshop.com',
            phone='+91 9876543210',
            address='Flat 402, Sunshine Heights, MG Road',
            city='Pune',
            state='Maharashtra',
            pincode='411001',
            total_amount=749.00,
            payment_method='UPI / GPay',
            payment_status='Paid',
            order_status='Out for Delivery',
            cake_summary='1x Royal Velvet Mother Supreme (1.0 kg)'
        )
        OrderItem.objects.create(
            order=ord_obj,
            cake=sample_cake,
            cake_name=sample_cake.name,
            price=749.00,
            quantity=1,
            weight_selected='1.0 kg'
        )
        print("Created sample order: ORD-98421")

    print("Seeding finished successfully!")

if __name__ == '__main__':
    run_seed()
