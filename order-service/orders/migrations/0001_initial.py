from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Order',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('user_id', models.IntegerField()),
                ('customer_name', models.CharField(blank=True, max_length=255)),
                ('status', models.CharField(choices=[('pending','Chờ xử lý'),('confirmed','Đã xác nhận'),('paid','Đã thanh toán'),('shipping','Đang giao'),('delivered','Đã giao'),('cancelled','Đã hủy')], default='pending', max_length=20)),
                ('total_price', models.FloatField(default=0)),
                ('address', models.TextField()),
                ('phone', models.CharField(blank=True, max_length=20)),
                ('payment_method', models.CharField(choices=[('cash','Tiền mặt'),('transfer','Chuyển khoản'),('card','Thẻ'),('momo','MoMo')], default='cash', max_length=20)),
                ('note', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'orders', 'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='OrderItem',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='orders.order')),
                ('product_id', models.IntegerField()),
                ('service_name', models.CharField(max_length=50)),
                ('product_name', models.CharField(max_length=255)),
                ('product_emoji', models.CharField(default='📦', max_length=10)),
                ('quantity', models.IntegerField()),
                ('unit_price', models.FloatField()),
            ],
            options={'db_table': 'order_items'},
        ),
    ]
