from django.db import models
import uuid

class Payment(models.Model):
    STATUS = [('pending','Đang xử lý'),('success','Thành công'),('failed','Thất bại'),('refunded','Hoàn tiền')]
    METHODS = [('cash','Tiền mặt'),('transfer','Chuyển khoản'),('card','Thẻ tín dụng'),('momo','MoMo')]

    order_id = models.IntegerField(unique=True)
    amount = models.FloatField()
    method = models.CharField(max_length=20, choices=METHODS, default='cash')
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    transaction_id = models.CharField(max_length=100, default='', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
