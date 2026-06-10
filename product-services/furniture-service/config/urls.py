from django.urls import path, include
urlpatterns = [
    path('furniture/', include('products.urls')),
    path('products/', include('products.urls')),
]
