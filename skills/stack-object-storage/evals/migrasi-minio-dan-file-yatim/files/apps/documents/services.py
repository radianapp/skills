import boto3
from django.conf import settings

from .models import Document

ALLOWED_CONTENT_TYPES = {"application/pdf", "image/jpeg", "image/png"}
MAX_SIZE_BYTES = 10 * 1024 * 1024


def upload(organization, uploaded_file):
    if uploaded_file.content_type not in ALLOWED_CONTENT_TYPES:
        raise ValueError("Tipe file tidak diizinkan")
    if uploaded_file.size > MAX_SIZE_BYTES:
        raise ValueError("Ukuran file melebihi 10 MB")
    return Document.objects.create(
        organization=organization,
        file=uploaded_file,
        original_filename=uploaded_file.name,
        content_type=uploaded_file.content_type,
        size_bytes=uploaded_file.size,
    )


def get_presigned_download_url(file_field, expires_in=3600):
    client = boto3.client(
        "s3",
        endpoint_url=settings.STORAGES["default"]["OPTIONS"]["endpoint_url"],
        aws_access_key_id=settings.STORAGES["default"]["OPTIONS"]["access_key"],
        aws_secret_access_key=settings.STORAGES["default"]["OPTIONS"]["secret_key"],
    )
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": file_field.storage.bucket_name, "Key": file_field.name},
        ExpiresIn=expires_in,
    )
