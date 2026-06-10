from django.db import models
import uuid
from datetime import date, timedelta

class Shipment(models.Model):
    STATUS = [
        ('processing','Đang xử lý'),('shipping','Đang giao'),
        ('delivered','Đã giao'),('failed','Giao thất bại'),
    ]
    order_id = models.IntegerField(unique=True)
    address = models.TextField()
    phone = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='processing')
    tracking_code = models.CharField(max_length=50, default='', blank=True)
    estimated_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'shipments'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            self.tracking_code = f"SM{uuid.uuid4().hex[:8].upper()}"
        if not self.estimated_date:
            self.estimated_date = date.today() + timedelta(days=3)
        super().save(*args, **kwargs)
