 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand

DATA = [
    dict(name='Son Môi Velvet Rouge #07', price=380000, old_price=450000, stock=64, rating=4.7, reviews_count=891, image_emoji='💄', badge='Sale', brand='MAC', skin_type='Tất cả', volume_ml=3, spf=None, is_cruelty_free=True, ingredients='Beeswax, Castor Oil, Vitamin E', description='Son lì siêu mịn, màu đỏ đô quyến rũ, lâu trôi 8 tiếng.'),
    dict(name='Kem Chống Nắng La Roche-Posay SPF50', price=485000, old_price=560000, stock=90, rating=4.8, reviews_count=2341, image_emoji='🧴', badge='Hot', brand='La Roche-Posay', skin_type='Nhạy cảm', volume_ml=50, spf=50, is_cruelty_free=False, ingredients='Mexoryl SX, Tinosorb S', description='Kem chống nắng hóa học dành cho da nhạy cảm, không gây kích ứng.'),
    dict(name='Serum Vitamin C 20% Skinceuticals', price=1890000, old_price=2200000, stock=30, rating=4.9, reviews_count=876, image_emoji='✨', badge='Premium', brand='SkinCeuticals', skin_type='Mọi loại da', volume_ml=30, spf=None, is_cruelty_free=False, ingredients='L-Ascorbic Acid 20%, Ferulic Acid', description='Serum vitamin C chuẩn y khoa, sáng da và chống oxy hóa mạnh.'),
    dict(name='Tẩy Trang Bioderma Micellar Water', price=185000, old_price=230000, stock=150, rating=4.7, reviews_count=4532, image_emoji='💧', badge='Bestseller', brand='Bioderma', skin_type='Nhạy cảm', volume_ml=250, spf=None, is_cruelty_free=False, ingredients='Micellar Solution, Cucumber Extract', description='Nước tẩy trang nhẹ nhàng, làm sạch sâu không cần rửa lại.'),
    dict(name='Phấn Nước Cushion LANEIGE', price=690000, old_price=820000, stock=55, rating=4.6, reviews_count=1234, image_emoji='🌸', badge='K-Beauty', brand='LANEIGE', skin_type='Khô/Thường', volume_ml=15, spf=50, is_cruelty_free=False, ingredients='Snow Mushroom Extract, Hyaluronic Acid', description='Phấn nước Hàn Quốc nổi tiếng, che phủ tốt, dưỡng ẩm.'),
    dict(name='Mặt Nạ Ngủ Laneige Water Sleeping', price=320000, old_price=390000, stock=80, rating=4.8, reviews_count=3210, image_emoji='😴', badge='K-Beauty', brand='LANEIGE', skin_type='Mọi loại da', volume_ml=70, spf=None, is_cruelty_free=False, ingredients='Sleepscent Technology, Minerals', description='Mặt nạ ngủ dưỡng ẩm qua đêm, thức dậy da căng mịn.'),
    dict(name='Kem Dưỡng Ẩm CeraVe Moisturizing', price=285000, old_price=350000, stock=120, rating=4.8, reviews_count=5678, image_emoji='🧴', badge='Derma', brand='CeraVe', skin_type='Khô/Nhạy cảm', volume_ml=340, spf=None, is_cruelty_free=False, ingredients='Ceramides, Hyaluronic Acid, Niacinamide', description='Kem dưỡng ẩm dermatologist-tested, phục hồi hàng rào da.'),
    dict(name='Son Dưỡng Môi Dior Addict', price=890000, old_price=1050000, stock=45, rating=4.7, reviews_count=432, image_emoji='💋', badge='Luxury', brand='Dior', skin_type='Tất cả', volume_ml=3, spf=None, is_cruelty_free=False, ingredients='Cherry Oil, Rose Wax', description='Son dưỡng môi cao cấp Dior, bóng mịn tự nhiên.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} beauty products'))
