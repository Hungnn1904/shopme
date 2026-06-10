from django.urls import path, include
urlpatterns = [
    path('sports/', include('products.urls')),
    path('products/', include('products.urls')),
]
