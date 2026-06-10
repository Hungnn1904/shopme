from django.urls import path, include
urlpatterns = [
    path('books/', include('products.urls')),
    path('products/', include('products.urls')),
]
