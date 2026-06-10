 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand

DATA = [
    dict(name='Mì Hảo Hảo Tôm Chua Cay', price=5000, old_price=6000, stock=2000, rating=4.5, reviews_count=12543, image_emoji='🍜', badge='Bestseller', brand='Acecook', weight_g=75, calories=350, expiry_days=365, is_organic=False, allergens='Gluten, Tôm', description='Mì ăn liền huyền thoại Việt Nam, vị tôm chua cay đặc trưng.'),
    dict(name='Sữa Tươi TH True Milk 1L', price=35000, old_price=38000, stock=500, rating=4.7, reviews_count=5432, image_emoji='🥛', badge='', brand='TH True Milk', weight_g=1000, calories=620, expiry_days=30, is_organic=False, allergens='Sữa', description='Sữa tươi thanh trùng không đường, giàu canxi.'),
    dict(name='Cà Phê Rang Xay Trung Nguyên', price=85000, old_price=100000, stock=300, rating=4.8, reviews_count=3210, image_emoji='☕', badge='VN Brand', brand='Trung Nguyên', weight_g=500, calories=0, expiry_days=730, is_organic=False, allergens='', description='Cà phê Buôn Ma Thuột rang xay đặc biệt, hương vị đậm đà.'),
    dict(name='Kẹo Dừa Bến Tre Hương Lá Dứa', price=45000, old_price=55000, stock=400, rating=4.6, reviews_count=1876, image_emoji='🍬', badge='Special', brand='Kẹo dừa BT', weight_g=200, calories=860, expiry_days=180, is_organic=False, allergens='Dừa, Sữa', description='Kẹo dừa thủ công Bến Tre, vị lá dứa thơm ngon.'),
    dict(name='Bánh Tráng Phơi Sương Tây Ninh', price=25000, old_price=30000, stock=600, rating=4.5, reviews_count=2341, image_emoji='🫓', badge='Local', brand='Tây Ninh Food', weight_g=300, calories=450, expiry_days=90, is_organic=False, allergens='Gluten', description='Bánh tráng truyền thống Tây Ninh, dai mềm thơm ngon.'),
    dict(name='Nước Mắm Phú Quốc Khải Hoàn', price=65000, old_price=80000, stock=250, rating=4.9, reviews_count=987, image_emoji='🫙', badge='Premium', brand='Khải Hoàn', weight_g=500, calories=30, expiry_days=730, is_organic=False, allergens='Cá', description='Nước mắm đảo Phú Quốc 40 độ đạm, hương vị truyền thống.'),
    dict(name='Trà Atiso Đà Lạt', price=55000, old_price=70000, stock=350, rating=4.6, reviews_count=1543, image_emoji='🍵', badge='Healthy', brand='Đà Lạt Tea', weight_g=200, calories=0, expiry_days=365, is_organic=True, allergens='', description='Trà atiso hữu cơ Đà Lạt, detox gan, làm mát cơ thể.'),
    dict(name='Snack Khoai Tây Pringles Original', price=65000, old_price=78000, stock=800, rating=4.4, reviews_count=4567, image_emoji='🥔', badge='', brand='Pringles', weight_g=165, calories=780, expiry_days=180, is_organic=False, allergens='Sữa, Gluten', description='Khoai tây ống giòn tan đặc trưng Pringles vị Original.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} foods'))
