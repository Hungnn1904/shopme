import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Payment
from .serializers import PaymentSerializer


class PayView(APIView):
    def post(self, request):
        order_id = request.data.get('order_id')
        amount = float(request.data.get('amount', 0))
        method = request.data.get('method', 'cash')

        if not order_id:
            return Response({'error': 'order_id required'}, status=400)

        payment, created = Payment.objects.get_or_create(
            order_id=order_id,
            defaults={'amount': amount, 'method': method}
        )

        # Simulate payment processing
        # Cash and transfer always succeed; card/momo simulate gateway
        payment.transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        payment.status = 'success'
        payment.save()

        return Response(PaymentSerializer(payment).data)


class PaymentStatusView(APIView):
    def get(self, request, order_id):
        try:
            payment = Payment.objects.get(order_id=order_id)
            return Response(PaymentSerializer(payment).data)
        except Payment.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)


class RefundView(APIView):
    def post(self, request, order_id):
        try:
            payment = Payment.objects.get(order_id=order_id)
            if payment.status != 'success':
                return Response({'error': 'Cannot refund non-successful payment'}, status=400)
            payment.status = 'refunded'
            payment.save()
            return Response(PaymentSerializer(payment).data)
        except Payment.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)
