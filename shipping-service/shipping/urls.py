from django.urls import path
from .views import CreateShipmentView, ShipmentStatusView, UpdateShipmentView

urlpatterns = [
    path('create', CreateShipmentView.as_view()),
    path('status/<int:order_id>', ShipmentStatusView.as_view()),
    path('<int:pk>/update', UpdateShipmentView.as_view()),
]
