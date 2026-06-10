from django.urls import path, include
urlpatterns = [
    path('laptops/', include('products.urls')),
    path('products/', include('products.urls')),
]
