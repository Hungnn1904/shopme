from django.db import models
class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.FloatField()
    old_price = models.FloatField(null=True, blank=True)
    stock = models.IntegerField(default=0)
    rating = models.FloatField(default=0)
    reviews_count = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    image_emoji = models.CharField(max_length=10, default='🍜')
    badge = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    brand = models.CharField(max_length=100, blank=True)
    weight_g = models.IntegerField(null=True, blank=True)
    calories = models.IntegerField(null=True, blank=True)
    expiry_days = models.IntegerField(null=True, blank=True)
    is_organic = models.BooleanField(default=False)
    allergens = models.CharField(max_length=255, blank=True)
    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
    def __str__(self): return self.name
