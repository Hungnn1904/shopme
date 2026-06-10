from django.urls import path
from .views import PayView, PaymentStatusView, RefundView

urlpatterns = [
    path('pay', PayView.as_view()),
    path('status/<int:order_id>', PaymentStatusView.as_view()),
    path('refund/<int:order_id>', RefundView.as_view()),
]
