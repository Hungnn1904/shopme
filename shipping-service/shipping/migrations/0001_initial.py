from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Shipment',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order_id', models.IntegerField(unique=True)),
                ('address', models.TextField()),
                ('phone', models.CharField(blank=True, max_length=20)),
                ('status', models.CharField(choices=[('processing','Đang xử lý'),('shipping','Đang giao'),('delivered','Đã giao'),('failed','Giao thất bại')], default='processing', max_length=20)),
                ('tracking_code', models.CharField(blank=True, default='', max_length=50)),
                ('estimated_date', models.DateField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'shipments', 'ordering': ['-created_at']},
        ),
    ]
