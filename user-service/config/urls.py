from django.urls import path, include

urlpatterns = [
    path('auth/', include('users.urls')),
    path('users/', include('users.user_urls')),
]
