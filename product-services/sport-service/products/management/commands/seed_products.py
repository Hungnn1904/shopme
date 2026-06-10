 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand

DATA = [
    dict(name='Cầu Lông Yonex Astrox 88D', price=3200000, old_price=4000000, stock=30, rating=4.8, reviews_count=543, image_emoji='🏸', badge='Pro', brand='Yonex', sport_type='Cầu lông', gender='Unisex', size='G4', is_indoor=True, weight_kg=0.084, description='Vợt cầu lông chuyên nghiệp, tấn công mạnh mẽ, tiêu chuẩn thi đấu.'),
    dict(name='Bóng Đá Nike Premier League', price=890000, old_price=1100000, stock=80, rating=4.6, reviews_count=876, image_emoji='⚽', badge='Official', brand='Nike', sport_type='Bóng đá', gender='Unisex', size='5', is_indoor=False, weight_kg=0.43, description='Bóng đá chính thức Premier League 2024-25, chất liệu cao cấp.'),
    dict(name='Bàn Bóng Bàn Butterfly FULLSIZE', price=6800000, old_price=8500000, stock=12, rating=4.7, reviews_count=123, image_emoji='🏓', badge='Pro', brand='Butterfly', sport_type='Bóng bàn', gender='Unisex', size='Tiêu chuẩn', is_indoor=True, weight_kg=65, description='Bàn bóng bàn chuyên nghiệp, mặt bàn 25mm, gấp gọn.'),
    dict(name='Xe Đạp Thể Thao Giant Escape 3', price=6200000, old_price=7500000, stock=18, rating=4.7, reviews_count=234, image_emoji='🚴', badge='Hot', brand='Giant', sport_type='Đạp xe', gender='Unisex', size='M', is_indoor=False, weight_kg=11.2, description='Xe đạp thể thao đường phố nhẹ nhàng, 24 tốc độ Shimano.'),
    dict(name='Thảm Yoga TPE 6mm', price=380000, old_price=480000, stock=200, rating=4.5, reviews_count=2341, image_emoji='🧘', badge='Sale', brand='Lululemon VN', sport_type='Yoga/Gym', gender='Unisex', size='183x61cm', is_indoor=True, weight_kg=1.1, description='Thảm yoga TPE eco-friendly, chống trượt 2 lớp, nhẹ mang đi.'),
    dict(name='Tạ Tay Điều Chỉnh 20kg', price=1850000, old_price=2300000, stock=40, rating=4.6, reviews_count=654, image_emoji='🏋️', badge='', brand='PowerBlock', sport_type='Gym', gender='Unisex', size='2-20kg', is_indoor=True, weight_kg=20, description='Tạ điều chỉnh thay thế 15 cặp tạ, tiết kiệm không gian.'),
    dict(name='Vợt Tennis Wilson Clash 100', price=3890000, old_price=4800000, stock=25, rating=4.8, reviews_count=321, image_emoji='🎾', badge='Pro', brand='Wilson', sport_type='Tennis', gender='Unisex', size='G2', is_indoor=False, weight_kg=0.295, description='Vợt tennis mềm dẻo, kiểm soát tốt cho người chơi trung bình.'),
    dict(name='Bể Bơi Phao Intex 366cm', price=1490000, old_price=1900000, stock=35, rating=4.3, reviews_count=432, image_emoji='🏊', badge='Summer', brand='Intex', sport_type='Bơi lội', gender='Unisex', size='366x76cm', is_indoor=False, weight_kg=8.5, description='Bể bơi phao gia đình cỡ lớn, dễ lắp ráp, bền mùa hè.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} sport products'))
