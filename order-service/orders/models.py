from django.db import models

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending','Chờ xử lý'),('confirmed','Đã xác nhận'),
        ('paid','Đã thanh toán'),('shipping','Đang giao'),('delivered','Đã giao'),('cancelled','Đã hủy'),
    ]
    PAYMENT_METHODS = [('cash','Tiền mặt'),('transfer','Chuyển khoản'),('card','Thẻ'),('momo','MoMo')]

    user_id = models.IntegerField()
    customer_name = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_price = models.FloatField(default=0)
    address = models.TextField()
    phone = models.CharField(max_length=20, blank=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='cash')
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.id} - {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product_id = models.IntegerField()
    service_name = models.CharField(max_length=50)
    product_name = models.CharField(max_length=255)
    product_emoji = models.CharField(max_length=10, default='📦')
    quantity = models.IntegerField()
    unit_price = models.FloatField()

    class Meta:
        db_table = 'order_items'

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
