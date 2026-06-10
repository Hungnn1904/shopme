from django.urls import path, include
urlpatterns = [
    path('beauty/', include('products.urls')),
    path('products/', include('products.urls')),
]
