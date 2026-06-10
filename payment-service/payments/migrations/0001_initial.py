from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Payment',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order_id', models.IntegerField(unique=True)),
                ('amount', models.FloatField()),
                ('method', models.CharField(choices=[('cash','Tiền mặt'),('transfer','Chuyển khoản'),('card','Thẻ tín dụng'),('momo','MoMo')], default='cash', max_length=20)),
                ('status', models.CharField(choices=[('pending','Đang xử lý'),('success','Thành công'),('failed','Thất bại'),('refunded','Hoàn tiền')], default='pending', max_length=20)),
                ('transaction_id', models.CharField(blank=True, default='', max_length=100)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'payments', 'ordering': ['-created_at']},
        ),
    ]
