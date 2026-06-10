# Cart data is stored in Redis, no DB models needed.
##
# cart/models.py
##class Cart(models.Model):
##	user_id	= models.IntegerField()  # Reference to user-service
##	created_at = models.DateTimeField(auto_now_add=True)
##
##class CartItem(models.Model):
##	cart   	= models.ForeignKey(Cart, on_delete=models.CASCADE)
##	product_id = models.CharField(max_length=50)  # e.g. 'laptop_1'
##	service	= models.CharField(max_length=50)  # e.g. 'laptop'
##	quantity   = models.IntegerField(default=1)
##	price  	= models.FloatField()          	# Snapshot at add time
##

