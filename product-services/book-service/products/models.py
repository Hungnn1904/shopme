from django.db import models
class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.FloatField()
    old_price = models.FloatField(null=True, blank=True)
    stock = models.IntegerField(default=0)
    rating = models.FloatField(default=0)
    reviews_count = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    image_emoji = models.CharField(max_length=10, default='📚')
    badge = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.CharField(max_length=255, blank=True)
    publisher = models.CharField(max_length=255, blank=True)
    isbn = models.CharField(max_length=20, blank=True)
    pages = models.IntegerField(null=True, blank=True)
    language = models.CharField(max_length=30, blank=True)
    genre = models.CharField(max_length=50, blank=True)
    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
    def __str__(self): return self.name
