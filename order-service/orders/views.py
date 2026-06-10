import requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Order, OrderItem
from .serializers import OrderSerializer


class OrderListView(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        qs = Order.objects.all()
        if user_id:
            qs = qs.filter(user_id=user_id)
        return Response(OrderSerializer(qs, many=True).data)

    def post(self, request):
        data = request.data
        items_data = data.get('items', [])
        if not items_data:
            return Response({'error': 'No items'}, status=400)

        total = sum(float(i.get('unit_price', 0)) * int(i.get('quantity', 1)) for i in items_data)

        order = Order.objects.create(
            user_id=data.get('user_id', 0),
            customer_name=data.get('customer_name', ''),
            address=data.get('address', ''),
            phone=data.get('phone', ''),
            payment_method=data.get('payment_method', 'cash'),
            note=data.get('note', ''),
            total_price=total,
            status='pending',
        )
        for item in items_data:
            OrderItem.objects.create(
                order=order,
                product_id=item['product_id'],
                service_name=item.get('service_name', ''),
                product_name=item.get('product_name', ''),
                product_emoji=item.get('image_emoji', '📦'),
                quantity=int(item.get('quantity', 1)),
                unit_price=float(item.get('unit_price', 0)),
            )

        # Trigger payment
        try:
            pay_resp = requests.post(
                f"{settings.PAYMENT_SERVICE_URL}/payment/pay",
                json={'order_id': order.id, 'amount': total, 'method': order.payment_method},
                timeout=5
            )
            if pay_resp.status_code == 200:
                order.status = 'paid'
                order.save()
                # Trigger shipping
                requests.post(
                    f"{settings.SHIPPING_SERVICE_URL}/shipping/create",
                    json={'order_id': order.id, 'address': order.address, 'phone': order.phone},
                    timeout=5
                )
        except Exception:
            pass  # Payment async – OK for now

        return Response(OrderSerializer(order).data, status=201)


class OrderDetailView(APIView):
    def get(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
            return Response(OrderSerializer(order).data)
        except Order.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)

    def put(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
            new_status = request.data.get('status')
            if new_status:
                order.status = new_status
                order.save()
            return Response(OrderSerializer(order).data)
        except Order.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)
