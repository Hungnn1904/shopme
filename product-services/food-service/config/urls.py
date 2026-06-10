from django.urls import path, include
urlpatterns = [
    path('foods/', include('products.urls')),
    path('products/', include('products.urls')),
]
