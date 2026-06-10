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
                ('image_emoji', models.CharField(default='💻', max_length=10)),
                ('badge', models.CharField(blank=True, max_length=30)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('brand', models.CharField(blank=True, max_length=100)),
                ('cpu', models.CharField(blank=True, max_length=100)),
                ('ram', models.CharField(blank=True, max_length=50)),
                ('storage', models.CharField(blank=True, max_length=50)),
                ('gpu', models.CharField(blank=True, max_length=100)),
                ('screen_size', models.CharField(blank=True, max_length=20)),
                ('battery_hours', models.IntegerField(blank=True, null=True)),
                ('os', models.CharField(blank=True, max_length=50)),
                ('weight_kg', models.FloatField(blank=True, null=True)),
            ],
            options={'db_table': 'products', 'ordering': ['-created_at']},
        ),
    ]
