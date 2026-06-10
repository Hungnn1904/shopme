from django.urls import path, include
urlpatterns = [
    path('tablets/', include('products.urls')),
    path('products/', include('products.urls')),
]
