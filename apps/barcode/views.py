from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
import qrcode
from io import BytesIO
from django.core.files import File
from PIL import Image
from barcode import get_barcode_class
from barcode.writer import ImageWriter
from .models import Barcode, LabelTemplate
from .serializers import BarcodeSerializer, LabelTemplateSerializer


class BarcodeViewSet(viewsets.ModelViewSet):
    queryset = Barcode.objects.select_related('product').all()
    serializer_class = BarcodeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'barcode_type', 'is_primary']
    search_fields = ['product__name', 'barcode_value']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        barcode = self.get_object()
        
        if barcode.barcode_type == 'qr':
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(barcode.barcode_value)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            file_name = f"qr_{barcode.product.sku}.png"
            barcode.generated_image.save(file_name, File(buffer), save=False)
            buffer.close()
        else:
            # Generate standard barcode
            barcode_class = get_barcode_class(barcode.barcode_type)
            barcode_instance = barcode_class(barcode.barcode_value, writer=ImageWriter())
            
            buffer = BytesIO()
            barcode_instance.write(buffer)
            buffer.seek(0)
            img = Image.open(buffer)
            
            file_name = f"barcode_{barcode.product.sku}.png"
            barcode.generated_image.save(file_name, File(buffer), save=False)
            buffer.close()
        
        barcode.save()
        return Response({'status': 'generated', 'image_url': barcode.generated_image.url})


class LabelTemplateViewSet(viewsets.ModelViewSet):
    queryset = LabelTemplate.objects.all()
    serializer_class = LabelTemplateSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']
