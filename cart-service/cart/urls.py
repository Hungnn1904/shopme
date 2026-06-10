from django.urls import path
from .views import CartView, CartAddView, CartItemView, CartClearView

urlpatterns = [
    path('', CartView.as_view()),
    path('add', CartAddView.as_view()),
    path('item/<str:item_key>', CartItemView.as_view()),
    path('clear', CartClearView.as_view()),
]
