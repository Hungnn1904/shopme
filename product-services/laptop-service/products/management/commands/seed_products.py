 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from products.models import Product


LAPTOPS = [
    dict(name='MacBook Air M3 13"', price=28990000, old_price=32000000, stock=45,
         rating=4.9, reviews_count=1203, image_emoji='💻', badge='Hot',
         brand='Apple', cpu='Apple M3', ram='8GB', storage='256GB SSD',
         gpu='10-core GPU', screen_size='13.6"', battery_hours=18, os='macOS',
         weight_kg=1.24,
         description='MacBook Air mỏng nhất từ trước đến nay, chip M3 siêu mạnh, pin cực bền.'),
    dict(name='Dell XPS 15 OLED', price=42000000, old_price=48000000, stock=20,
         rating=4.8, reviews_count=567, image_emoji='🖥️', badge='Sale',
         brand='Dell', cpu='Intel Core i7-13700H', ram='16GB DDR5', storage='512GB NVMe',
         gpu='NVIDIA RTX 4060', screen_size='15.6"', battery_hours=10, os='Windows 11',
         weight_kg=1.86,
         description='Laptop sáng tạo chuyên nghiệp, màn hình OLED 3.5K tuyệt đẹp.'),
    dict(name='ASUS ROG Zephyrus G14', price=35500000, old_price=39000000, stock=30,
         rating=4.7, reviews_count=892, image_emoji='🎮', badge='Gaming',
         brand='ASUS', cpu='AMD Ryzen 9 7940HS', ram='16GB DDR5', storage='1TB NVMe',
         gpu='NVIDIA RTX 4060', screen_size='14"', battery_hours=10, os='Windows 11',
         weight_kg=1.72,
         description='Gaming laptop siêu gọn nhẹ, hiệu năng đỉnh cao.'),
    dict(name='Lenovo ThinkPad X1 Carbon', price=38000000, old_price=43000000, stock=15,
         rating=4.6, reviews_count=324, image_emoji='💼', badge='Business',
         brand='Lenovo', cpu='Intel Core i7-1365U', ram='16GB LPDDR5', storage='512GB SSD',
         screen_size='14"', battery_hours=15, os='Windows 11 Pro', weight_kg=1.12,
         description='Laptop doanh nhân siêu nhẹ, bền bỉ, bảo mật cao.'),
    dict(name='HP Pavilion 15 Gaming', price=18500000, old_price=21000000, stock=60,
         rating=4.4, reviews_count=1543, image_emoji='🎯', badge='Sale',
         brand='HP', cpu='AMD Ryzen 5 7535HS', ram='8GB DDR5', storage='512GB SSD',
         gpu='NVIDIA RTX 3050', screen_size='15.6"', battery_hours=7, os='Windows 11',
         weight_kg=2.25,
         description='Laptop gaming giá rẻ, cấu hình ổn định cho sinh viên.'),
    dict(name='Acer Swift 3 OLED', price=19900000, old_price=23000000, stock=40,
         rating=4.5, reviews_count=678, image_emoji='✨', badge='New',
         brand='Acer', cpu='Intel Core i5-1340P', ram='16GB LPDDR5', storage='512GB SSD',
         screen_size='14"', battery_hours=12, os='Windows 11', weight_kg=1.25,
         description='Laptop văn phòng OLED mỏng nhẹ, màu sắc sống động.'),
    dict(name='MSI Titan GT77', price=79000000, old_price=85000000, stock=8,
         rating=4.9, reviews_count=145, image_emoji='🏆', badge='Flagship',
         brand='MSI', cpu='Intel Core i9-13980HX', ram='64GB DDR5', storage='2TB NVMe',
         gpu='NVIDIA RTX 4090', screen_size='17.3"', battery_hours=5, os='Windows 11',
         weight_kg=3.3,
         description='Con quái vật gaming, hiệu năng số 1 thị trường.'),
    dict(name='Xiaomi Book Pro 14', price=16500000, old_price=19000000, stock=55,
         rating=4.3, reviews_count=456, image_emoji='📱', badge='Sale',
         brand='Xiaomi', cpu='Intel Core i5-1240P', ram='16GB LPDDR5', storage='512GB SSD',
         screen_size='14"', battery_hours=11, os='Windows 11', weight_kg=1.4,
         description='Laptop giá tốt thiết kế đẹp, màn hình 2.8K sắc nét.'),
]


class Command(BaseCommand):
    help = 'Seed laptop products'

    def handle(self, *args, **kwargs):
        if Product.objects.exists():
            self.stdout.write('Already seeded.')
            return
        for data in LAPTOPS:
            Product.objects.create(**data)
        self.stdout.write(self.style.SUCCESS(f'✅ Seeded {len(LAPTOPS)} laptops'))
