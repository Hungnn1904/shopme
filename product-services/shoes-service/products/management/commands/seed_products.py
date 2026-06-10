 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand

DATA = [
    dict(name='Nike Air Force 1 White', price=2650000, old_price=3200000, stock=120, rating=4.8, reviews_count=4321, image_emoji='👟', badge='Classic', brand='Nike', gender='Unisex', size_range='36-45', color='Trắng', material='Da tổng hợp', sport_type='Lifestyle', description='Đôi giày huyền thoại, thiết kế bất hủ mọi thời đại.'),
    dict(name='Adidas Ultraboost 23', price=3990000, old_price=4800000, stock=60, rating=4.7, reviews_count=1876, image_emoji='🏃', badge='Running', brand='Adidas', gender='Unisex', size_range='36-46', color='Đen/Trắng', material='Primeknit', sport_type='Chạy bộ', description='Đệm Boost tối ưu cho chạy bộ đường dài.'),
    dict(name='Converse Chuck Taylor All Star', price=1490000, old_price=1900000, stock=200, rating=4.6, reviews_count=6789, image_emoji='👟', badge='Sale', brand='Converse', gender='Unisex', size_range='35-45', color='Đen/Trắng/Đỏ', material='Canvas', sport_type='Lifestyle', description='Giày canvas kinh điển phong cách Mỹ.'),
    dict(name='Puma Suede Classic', price=1890000, old_price=2300000, stock=80, rating=4.5, reviews_count=987, image_emoji='👟', badge='', brand='Puma', gender='Unisex', size_range='36-45', color='Xanh navy', material='Da lộn', sport_type='Lifestyle', description='Giày da lộn vintage phong cách retro.'),
    dict(name="Biti's Hunter X Camo", price=690000, old_price=850000, stock=150, rating=4.4, reviews_count=3456, image_emoji='👟', badge='VN Brand', brand="Biti's", gender='Unisex', size_range='36-43', color='Xanh rêu', material='Vai ky thuat', sport_type='Lifestyle', description='Giay Viet Nam chat luong cao, thiet ke camo hien dai.'),
    dict(name='Nike React Infinity Run 4', price=3290000, old_price=3800000, stock=45, rating=4.8, reviews_count=765, image_emoji='🏃', badge='Hot', brand='Nike', gender='Unisex', size_range='36-46', color='Xanh/Cam', material='Mesh', sport_type='Chạy bộ', description='Giày chạy bộ giảm chấn tối đa, bảo vệ đầu gối.'),
    dict(name='Vans Old Skool Pro', price=1590000, old_price=2000000, stock=90, rating=4.6, reviews_count=2109, image_emoji='🛹', badge='Skate', brand='Vans', gender='Unisex', size_range='35-45', color='Đen trắng', material='Canvas+Da', sport_type='Skate', description='Giày skate huyền thoại, durable rubber outsole.'),
    dict(name='New Balance 574 Heritage', price=2190000, old_price=2700000, stock=55, rating=4.7, reviews_count=1432, image_emoji='👟', badge='Retro', brand='New Balance', gender='Unisex', size_range='36-45', color='Xám/Navy', material='Suede+Mesh', sport_type='Lifestyle', description='Sneaker retro vintage, êm chân cả ngày.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} shoes'))
