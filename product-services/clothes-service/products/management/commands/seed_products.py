 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from products.models import Product

DATA = [
    dict(name='Áo Khoác Bomber Unisex Y2K', price=450000, old_price=680000, stock=87, rating=4.6, reviews_count=342, image_emoji='🧥', badge='Sale', brand='Local Brand', gender='Unisex', size='M,L,XL', color='Đen', material='Polyester', style='Streetwear', description='Bomber cổ điển phong cách Y2K, chất liệu bóng cao cấp.'),
    dict(name='Áo Phông Oversize Nam', price=250000, old_price=320000, stock=200, rating=4.5, reviews_count=1234, image_emoji='👕', badge='Hot', brand='Local Brand', gender='Nam', size='M,L,XL,XXL', color='Trắng/Đen/Xám', material='Cotton', style='Casual', description='Form rộng thoải mái, cotton 100% mát mẻ.'),
    dict(name='Váy Midi Hoa Nhí Nữ', price=380000, old_price=520000, stock=65, rating=4.7, reviews_count=567, image_emoji='👗', badge='New', brand='Rosé Fashion', gender='Nữ', size='S,M,L', color='Hồng/Trắng', material='Voan', style='Feminine', description='Váy hoa nhí dịu dàng, phù hợp đi chơi, đi làm.'),
    dict(name='Quan Jean Skinny Nam', price=490000, old_price=650000, stock=90, rating=4.4, reviews_count=876, image_emoji='👖', badge='Sale', brand="Levi's VN", gender='Nam', size='28,29,30,31,32', color='Xanh nhat', material='Denim', style='Casual', description='Jean co gian 4 chieu, ton dang, ben mau.'),
    dict(name='Hoodie Unisex Fleece', price=620000, old_price=800000, stock=75, rating=4.8, reviews_count=1098, image_emoji='🧥', badge='Hot', brand='Routine', gender='Unisex', size='S,M,L,XL', color='Be/Đen/Xanh', material='Fleece', style='Casual', description='Hoodie nỉ dày dặn, ấm áp, nhiều màu sắc.'),
    dict(name='Áo Dài Cách Tân Nữ', price=780000, old_price=1000000, stock=40, rating=4.9, reviews_count=234, image_emoji='👘', badge='Special', brand='Áo Dài Việt', gender='Nữ', size='S,M,L', color='Đỏ/Xanh/Tím', material='Lụa', style='Traditional', description='Áo dài cách tân hiện đại, phù hợp dịp lễ Tết.'),
    dict(name='Áo Thun Polo Nam Business', price=350000, old_price=450000, stock=110, rating=4.3, reviews_count=654, image_emoji='👔', badge='', brand='Canifa', gender='Nam', size='M,L,XL', color='Trắng/Navy/Đen', material='Cotton CVC', style='Business Casual', description='Áo polo lịch sự phù hợp công sở và đi chơi.'),
    dict(name='Quần Lửng Nữ Kẻ Sọc', price=290000, old_price=380000, stock=80, rating=4.4, reviews_count=432, image_emoji='👗', badge='Sale', brand='Zara VN', gender='Nữ', size='S,M,L,XL', color='Đen trắng', material='Cotton blend', style='Casual', description='Quần lửng kẻ sọc năng động, thích hợp mùa hè.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} clothes'))
