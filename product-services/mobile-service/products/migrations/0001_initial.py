from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Product',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255)),
                ('price', models.FloatField()),
                ('old_price', models.FloatField(blank=True, null=True)),
                ('stock', models.IntegerField(default=0)),
                ('rating', models.FloatField(default=0)),
                ('reviews_count', models.IntegerField(default=0)),
                ('description', models.TextField(blank=True)),
                ('image_emoji', models.CharField(default='📱', max_length=10)),
                ('badge', models.CharField(blank=True, max_length=30)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('brand', models.CharField(blank=True, max_length=100)),
                ('os', models.CharField(blank=True, max_length=50)),
                ('ram', models.CharField(blank=True, max_length=50)),
                ('storage', models.CharField(blank=True, max_length=50)),
                ('camera_mp', models.IntegerField(blank=True, null=True)),
                ('screen_size', models.CharField(blank=True, max_length=20)),
                ('battery_mah', models.IntegerField(blank=True, null=True)),
                ('has_5g', models.BooleanField(default=False)),
            ],
            options={'db_table': 'products', 'ordering': ['-created_at']},
        ),
    ]
