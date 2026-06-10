 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand

DATA = [
    dict(name='iPad Pro M4 11"', price=22990000, old_price=26000000, stock=35, rating=4.9, reviews_count=1234, image_emoji='📱', badge='Hot', brand='Apple', os='iPadOS 17', ram='8GB', storage='256GB', screen_size='11"', has_pen=True, has_cellular=False, description='iPad mạnh nhất, chip M4, màn hình OLED tuyệt đỉnh.'),
    dict(name='Samsung Galaxy Tab S9+', price=19990000, old_price=23000000, stock=25, rating=4.8, reviews_count=876, image_emoji='📱', badge='Sale', brand='Samsung', os='Android 14', ram='12GB', storage='256GB', screen_size='12.4"', has_pen=True, has_cellular=True, description='Tab Android cao cấp nhất, kèm S-Pen, màn AMOLED 120Hz.'),
    dict(name='Xiaomi Pad 6 Pro', price=8990000, old_price=11000000, stock=60, rating=4.5, reviews_count=654, image_emoji='📟', badge='Sale', brand='Xiaomi', os='Android 13', ram='8GB', storage='128GB', screen_size='11"', has_pen=False, has_cellular=False, description='Tablet giá rẻ cấu hình mạnh, màn 144Hz.'),
    dict(name='iPad Air M2 13"', price=19490000, old_price=22000000, stock=30, rating=4.8, reviews_count=543, image_emoji='📱', badge='New', brand='Apple', os='iPadOS 17', ram='8GB', storage='128GB', screen_size='13"', has_pen=True, has_cellular=False, description='iPad Air màn lớn, chip M2, mỏng nhẹ hoàn hảo.'),
    dict(name='Lenovo Tab P12 Pro', price=11500000, old_price=14000000, stock=20, rating=4.4, reviews_count=321, image_emoji='📟', badge='', brand='Lenovo', os='Android 13', ram='8GB', storage='256GB', screen_size='12.6"', has_pen=True, has_cellular=False, description='Tablet Lenovo cao cấp, màn AMOLED 2K, âm thanh Dolby.'),
    dict(name='Amazon Fire HD 10', price=4200000, old_price=5500000, stock=80, rating=4.2, reviews_count=1876, image_emoji='📖', badge='Budget', brand='Amazon', os='Fire OS', ram='3GB', storage='32GB', screen_size='10.1"', has_pen=False, has_cellular=False, description='Tablet giá rẻ nhất, phù hợp xem phim và đọc sách.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} tablets'))
