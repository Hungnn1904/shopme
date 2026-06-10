 # -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from users.models import User


class Command(BaseCommand):
    help = 'Seed initial users'

    def handle(self, *args, **kwargs):
        if User.objects.filter(username='admin').exists():
            self.stdout.write('Already seeded.')
            return

        User.objects.create_superuser(
            username='admin', email='admin@shopme.vn',
            password='admin123', role='admin',
            first_name='Admin', last_name='ShopMe'
        )
        User.objects.create_user(
            username='staff1', email='staff@shopme.vn',
            password='staff123', role='staff',
            first_name='Nhân viên', last_name='ShopMe'
        )
        User.objects.create_user(
            username='customer1', email='customer@shopme.vn',
            password='cust123', role='customer',
            first_name='Nguyễn', last_name='Văn A', phone='0901234567'
        )
        self.stdout.write(self.style.SUCCESS('✅ Users seeded: admin/admin123, staff1/staff123, customer1/cust123'))
