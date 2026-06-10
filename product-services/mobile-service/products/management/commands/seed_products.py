 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from products.models import Product

DATA = [
    dict(name='iPhone 15 Pro Max', price=33990000, old_price=37000000, stock=50, rating=4.9, reviews_count=2341, image_emoji='📱', badge='Hot', brand='Apple', os='iOS 17', ram='8GB', storage='256GB', camera_mp=48, screen_size='6.7"', battery_mah=4422, has_5g=True, description='iPhone mạnh nhất 2024, chip A17 Pro, camera 48MP chuyên nghiệp.'),
    dict(name='Samsung Galaxy S24 Ultra', price=31990000, old_price=35000000, stock=40, rating=4.8, reviews_count=1876, image_emoji='📱', badge='Sale', brand='Samsung', os='Android 14', ram='12GB', storage='256GB', camera_mp=200, screen_size='6.8"', battery_mah=5000, has_5g=True, description='Android flagship, bút S-Pen tích hợp, camera 200MP.'),
    dict(name='Xiaomi 14 Ultra', price=21990000, old_price=25000000, stock=35, rating=4.7, reviews_count=987, image_emoji='📱', badge='New', brand='Xiaomi', os='Android 14', ram='16GB', storage='512GB', camera_mp=50, screen_size='6.73"', battery_mah=5000, has_5g=True, description='Camera Leica đỉnh cao, sạc siêu nhanh 90W.'),
    dict(name='OPPO Find X7 Pro', price=19500000, old_price=22000000, stock=45, rating=4.6, reviews_count=654, image_emoji='📱', badge='Sale', brand='OPPO', os='Android 14', ram='12GB', storage='256GB', camera_mp=50, screen_size='6.82"', battery_mah=5000, has_5g=True, description='Hasselblad camera, màn hình LTPO 120Hz.'),
    dict(name='Vivo X100 Pro', price=18990000, old_price=21000000, stock=30, rating=4.5, reviews_count=432, image_emoji='📱', badge='New', brand='Vivo', os='Android 14', ram='16GB', storage='256GB', camera_mp=50, screen_size='6.78"', battery_mah=5400, has_5g=True, description='Chip Dimensity 9300, camera Zeiss chuyên nghiệp.'),
    dict(name='Samsung Galaxy A55', price=9490000, old_price=11000000, stock=100, rating=4.4, reviews_count=2156, image_emoji='📱', badge='Sale', brand='Samsung', os='Android 14', ram='8GB', storage='128GB', camera_mp=50, screen_size='6.6"', battery_mah=5000, has_5g=True, description='Tầm trung cao cấp, thiết kế sang trọng, pin bền.'),
    dict(name='Redmi Note 13 Pro+', price=7990000, old_price=9500000, stock=120, rating=4.3, reviews_count=3421, image_emoji='📱', badge='Sale', brand='Xiaomi', os='Android 13', ram='12GB', storage='256GB', camera_mp=200, screen_size='6.67"', battery_mah=5000, has_5g=True, description='Camera 200MP giá rẻ, sạc 120W siêu tốc.'),
    dict(name='iPhone SE 3', price=11990000, old_price=13500000, stock=60, rating=4.2, reviews_count=876, image_emoji='📱', badge='', brand='Apple', os='iOS 17', ram='4GB', storage='64GB', camera_mp=12, screen_size='4.7"', battery_mah=2018, has_5g=True, description='iPhone nhỏ gọn, chip A15 Bionic mạnh mẽ.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        if __import__('products.models', fromlist=['Product']).Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA:
            __import__('products.models', fromlist=['Product']).Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} mobiles'))
