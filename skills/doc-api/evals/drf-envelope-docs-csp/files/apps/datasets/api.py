from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, serializers, status, viewsets
from rest_framework.views import APIView

from apps.core.api.pagination import EnvelopePagination
from apps.core.api.responses import success_response
from .models import Dataset


class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "name", "rows"]


class DatasetDetailView(APIView):
    @extend_schema(responses={200: DatasetSerializer})
    def get(self, request, pk: int):
        return success_response(request, DatasetSerializer(get_object_or_404(Dataset, pk=pk)).data)


class DatasetViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = Dataset.objects.order_by("id")
    serializer_class = DatasetSerializer
    pagination_class = EnvelopePagination

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(request, serializer.data, "Dataset dibuat.", status.HTTP_201_CREATED)
