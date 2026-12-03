# apps/core/api/pagination.py
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .responses import build_meta


class EnvelopePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100  # batas atas: klien tidak bisa minta 1 juta baris

    def get_paginated_response(self, data):
        p = self.page.paginator
        return Response({
            "success": True,
            "message": "Success",
            "data": data,
            "errors": None,
            "meta": build_meta(self.request, {"pagination": {
                "page": self.page.number,
                "page_size": p.per_page,
                "total_pages": p.num_pages,
                "total_items": p.count,
                "has_next": self.page.has_next(),
                "has_previous": self.page.has_previous(),
            }}),
        })

    def get_paginated_response_schema(self, schema):
        return {"type": "object", "properties": {
            "success": {"type": "boolean"}, "message": {"type": "string"}, "data": schema,
            "errors": {"nullable": True}, "meta": {"type": "object"},
        }}
