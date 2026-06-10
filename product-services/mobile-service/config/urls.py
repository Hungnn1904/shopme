from django.urls import path, include
urlpatterns = [
    path('mobiles/', include('products.urls')),
    path('products/', include('products.urls')),
]
