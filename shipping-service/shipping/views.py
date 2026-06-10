from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Shipment
from .serializers import ShipmentSerializer


class CreateShipmentView(APIView):
    def post(self, request):
        order_id = request.data.get('order_id')
        if not order_id:
            return Response({'error': 'order_id required'}, status=400)
        shipment, created = Shipment.objects.get_or_create(
            order_id=order_id,
            defaults={
                'address': request.data.get('address', ''),
                'phone': request.data.get('phone', ''),
            }
        )
        return Response(ShipmentSerializer(shipment).data, status=201 if created else 200)


class ShipmentStatusView(APIView):
    def get(self, request, order_id):
        try:
            s = Shipment.objects.get(order_id=order_id)
            return Response(ShipmentSerializer(s).data)
        except Shipment.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)


class UpdateShipmentView(APIView):
    def put(self, request, pk):
        try:
            s = Shipment.objects.get(pk=pk)
            new_status = request.data.get('status')
            if new_status:
                s.status = new_status
                s.save()
            return Response(ShipmentSerializer(s).data)
        except Shipment.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)
