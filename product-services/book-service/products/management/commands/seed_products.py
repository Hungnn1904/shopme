 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand

DATA = [
    dict(name='Đắc Nhân Tâm', price=86000, old_price=108000, stock=500, rating=4.9, reviews_count=12453, image_emoji='📖', badge='Bestseller', author='Dale Carnegie', publisher='NXB Tổng hợp', isbn='978-604-1-12345-6', pages=320, language='Tiếng Việt', genre='Kỹ năng sống', description='Cuốn sách hay nhất mọi thời đại về nghệ thuật giao tiếp.'),
    dict(name='Nhà Giả Kim', price=79000, old_price=98000, stock=300, rating=4.8, reviews_count=8765, image_emoji='📚', badge='Classic', author='Paulo Coelho', publisher='NXB Hội Nhà Văn', isbn='978-604-2-23456-7', pages=228, language='Tiếng Việt', genre='Văn học', description='Hành trình tìm kiếm vận mệnh và ước mơ của một người chăn cừu.'),
    dict(name='Atomic Habits', price=118000, old_price=145000, stock=200, rating=4.9, reviews_count=5432, image_emoji='🔥', badge='Hot', author='James Clear', publisher='NXB Lao Động', isbn='978-604-3-34567-8', pages=320, language='Tiếng Việt', genre='Kỹ năng sống', description='Phương pháp xây dựng thói quen tốt và loại bỏ thói quen xấu.'),
    dict(name='Clean Code', price=245000, old_price=290000, stock=80, rating=4.7, reviews_count=2341, image_emoji='💻', badge='Tech', author='Robert C. Martin', publisher='NXB Khoa học', isbn='978-604-4-45678-9', pages=431, language='Tiếng Việt', genre='Lập trình', description='Nghệ thuật viết code sạch, dễ đọc và bảo trì.'),
    dict(name='Sapiens: Lược Sử Loài Người', price=168000, old_price=210000, stock=150, rating=4.8, reviews_count=4321, image_emoji='🌍', badge='Must Read', author='Yuval Noah Harari', publisher='NXB Tri Thức', isbn='978-604-5-56789-0', pages=560, language='Tiếng Việt', genre='Lịch sử', description='Hành trình 70.000 năm của loài người từ thời tiền sử đến hiện đại.'),
    dict(name='Tư Duy Nhanh Và Chậm', price=145000, old_price=178000, stock=120, rating=4.7, reviews_count=3210, image_emoji='🧠', badge='Psychology', author='Daniel Kahneman', publisher='NXB Thế Giới', isbn='978-604-6-67890-1', pages=512, language='Tiếng Việt', genre='Tâm lý', description='Hai hệ thống tư duy và cách chúng ảnh hưởng đến quyết định của chúng ta.'),
    dict(name='Design Patterns - Gang of Four', price=389000, old_price=450000, stock=50, rating=4.8, reviews_count=1543, image_emoji='📐', badge='Dev', author='Erich Gamma et al', publisher='NXB Khoa học', isbn='978-604-7-78901-2', pages=395, language='English', genre='Lập trình', description='Kinh điển về các mẫu thiết kế phần mềm hướng đối tượng.'),
    dict(name='Outliers: Những Kẻ Xuất Chúng', price=98000, old_price=125000, stock=180, rating=4.6, reviews_count=2876, image_emoji='⭐', badge='', author='Malcolm Gladwell', publisher='NXB Trẻ', isbn='978-604-8-89012-3', pages=309, language='Tiếng Việt', genre='Kỹ năng sống', description='Bí mật đằng sau sự thành công của những người xuất chúng.'),
]

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        from products.models import Product
        if Product.objects.exists():
            self.stdout.write('Already seeded.'); return
        for d in DATA: Product.objects.create(**d)
        self.stdout.write(self.style.SUCCESS(f'Seeded {len(DATA)} books'))
