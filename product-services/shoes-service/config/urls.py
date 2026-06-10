from django.urls import path, include
urlpatterns = [
    path('shoes/', include('products.urls')),
    path('products/', include('products.urls')),
]
