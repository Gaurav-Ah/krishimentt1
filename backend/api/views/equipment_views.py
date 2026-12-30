from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from ..models import Equipment
from ..serializers import EquipmentSerializer


class IsSellerOrReadOnly(permissions.BasePermission):
    """Allow read access to anyone; allow writes only to the equipment seller."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.seller_id == getattr(request.user, 'id', None)


class EquipmentViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows equipment listings to be viewed or edited.
    """
    queryset = Equipment.objects.select_related('seller').all()
    serializer_class = EquipmentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsSellerOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'condition', 'seller']
    search_fields = ['title', 'description', 'location']
    ordering_fields = ['price', 'posted_date']
    ordering = ['-posted_date']

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)

    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Get all available equipment categories."""
        return Response({'categories': dict(Equipment.CATEGORY_CHOICES)})

    @action(detail=False, methods=['get'])
    def conditions(self, request):
        """Get all available equipment conditions."""
        return Response({'conditions': dict(Equipment.CONDITION_CHOICES)})
