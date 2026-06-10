from django.urls import path, include
urlpatterns = [
    path('clothes/', include('products.urls')),
    path('products/', include('products.urls')),
]
