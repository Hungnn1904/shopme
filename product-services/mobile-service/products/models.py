from django.db import models
class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.FloatField()
    old_price = models.FloatField(null=True, blank=True)
    stock = models.IntegerField(default=0)
    rating = models.FloatField(default=0)
    reviews_count = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    image_emoji = models.CharField(max_length=10, default='📱')
    badge = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    brand = models.CharField(max_length=100, blank=True)
    os = models.CharField(max_length=50, blank=True)
    ram = models.CharField(max_length=50, blank=True)
    storage = models.CharField(max_length=50, blank=True)
    camera_mp = models.IntegerField(null=True, blank=True)
    screen_size = models.CharField(max_length=20, blank=True)
    battery_mah = models.IntegerField(null=True, blank=True)
    has_5g = models.BooleanField(default=False)
    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
    def __str__(self): return self.name
