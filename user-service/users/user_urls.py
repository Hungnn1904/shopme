from django.urls import path
from .user_views import UserListView, UserDetailView

urlpatterns = [
    path('', UserListView.as_view()),
    path('<int:pk>/', UserDetailView.as_view()),
]
