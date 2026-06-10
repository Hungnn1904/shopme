 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand

DATA = [
    dict(name='Ghế Công Thái Học ErgoChair Pro', price=4500000, old_price=5800000, stock=25, rating=4.8, reviews_count=654, image_emoji='🪑', badge='Hot', material='Lưới mesh', color='Đen', width_cm=65, height_cm=120, weight_kg=18, room_type='Văn phòng', description='Ghế công thái học hỗ trợ lưng, ngồi làm việc 8 tiếng thoải mái.'),
    dict(name='Bàn Làm Việc Gỗ Tự Nhiên 120cm', price=2800000, old_price=3500000, stock=30, rating=4.6, reviews_count=432, image_emoji='🪵', badge='', material='Gỗ cao su', color='Nâu vân gỗ', width_cm=120, height_cm=75, weight_kg=35, room_type='Văn phòng/Phòng ngủ', description='Bàn làm việc gỗ cao su tự nhiên, sang trọng bền đẹp.'),
    dict(name='Kệ Sách Gỗ 5 Tầng', price=1850000, old_price=2300000, stock=50, rating=4.5, reviews_count=321, image_emoji='📚', badge='Sale', material='Gỗ MDF', color='Trắng/Nâu', width_cm=60, height_cm=180, weight_kg=28, room_type='Phòng khách/Phòng ngủ', description='Kệ sách 5 tầng hiện đại, tối giản, chứa được nhiều sách.'),
    dict(name='Sofa Góc L 3 Chỗ', price=8900000, old_price=12000000, stock=10, rating=4.7, reviews_count=234, image_emoji='🛋️', badge='Sale', material='Vải nỉ', color='Xám nhạt', width_cm=250, height_cm=85, weight_kg=75, room_type='Phòng khách', description='Sofa góc L chữ L rộng rãi, chất liệu vải bố cao cấp.'),
    dict(name='Giường Ngủ Gỗ 1m6 x 2m', price=5200000, old_price=6800000, stock=15, rating=4.7, reviews_count=345, image_emoji='🛏️', badge='', material='Gỗ sồi', color='Nâu đậm', width_cm=160, height_cm=35, weight_kg=80, room_type='Phòng ngủ', description='Giường gỗ sồi chắc chắn, thiết kế Scandinavian tối giản.'),
    dict(name='Đèn Bàn LED Chống Cận', price=485000, old_price=620000, stock=100, rating=4.6, reviews_count=1234, image_emoji='💡', badge='', material='Nhôm + Nhựa', color='Trắng/Đen', width_cm=40, height_cm=45, weight_kg=0.8, room_type='Bàn làm việc', description='Đèn bàn LED 3 mức sáng, điều chỉnh nhiệt độ màu, bảo vệ mắt.'),
    dict(name='Tủ Quần Áo 2 Cánh Trượt', price=4200000, old_price=5500000, stock=20, rating=4.5, reviews_count=187, image_emoji='🚪', badge='Sale', material='Gỗ MDF + Kính', color='Trắng mờ', width_cm=160, height_cm=210, weight_kg=95, room_type='Phòng ngủ', description='Tủ quần áo cửa trượt kính hiện đại, tiết kiệm không gian.'),
    dict(name='Bàn Cà Phê Kính Cường Lực', price=1290000, old_price=1680000, stock=40, rating=4.4, reviews_count=256, image_emoji='☕', badge='', material='Kính cường lực + Inox', color='Trong suốt', width_cm=90, height_cm=45, weight_kg=15, room_type='Phòng khách', description='Bàn trà kính cường lực chân inox, sang trọng tối giản.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} furniture'))
