"""
S3/MinIO storage service abstraction.

Provides a unified interface for file storage operations,
supporting both AWS S3 and MinIO for local development.
"""

import io
import uuid
from typing import BinaryIO

import boto3
import structlog
from botocore.exceptions import ClientError

from app.config import get_settings

settings = get_settings()
logger = structlog.get_logger(__name__)


class StorageService:
    """S3-compatible storage service with MinIO fallback for local dev."""

    def __init__(self):
        self._client = None

    @property
    def client(self):
        """Lazy-initialize S3 client."""
        if self._client is None:
            config = {
                "aws_access_key_id": settings.AWS_ACCESS_KEY_ID,
                "aws_secret_access_key": settings.AWS_SECRET_ACCESS_KEY,
                "region_name": settings.AWS_REGION,
            }
            if settings.AWS_S3_ENDPOINT_URL:
                config["endpoint_url"] = settings.AWS_S3_ENDPOINT_URL

            self._client = boto3.client("s3", **config)
        return self._client

    async def upload_file(
        self,
        file: BinaryIO,
        file_name: str,
        content_type: str = "application/octet-stream",
        folder: str = "resumes",
    ) -> str:
        """Upload a file to S3/MinIO.

        Args:
            file: File-like object to upload.
            file_name: Original file name.
            content_type: MIME type of the file.
            folder: S3 prefix/folder.

        Returns:
            S3 key of the uploaded file.
        """
        # Generate unique key
        unique_id = uuid.uuid4().hex[:12]
        extension = file_name.rsplit(".", 1)[-1] if "." in file_name else ""
        key = f"{folder}/{unique_id}_{file_name}"

        try:
            self.client.upload_fileobj(
                file,
                settings.AWS_S3_BUCKET,
                key,
                ExtraArgs={
                    "ContentType": content_type,
                    "ServerSideEncryption": "AES256",
                },
            )
            logger.info("file_uploaded", key=key, bucket=settings.AWS_S3_BUCKET)
            return key

        except ClientError as e:
            logger.error("file_upload_failed", key=key, error=str(e))
            raise

    async def download_file(self, key: str) -> bytes:
        """Download a file from S3/MinIO.

        Args:
            key: S3 key of the file.

        Returns:
            File content as bytes.
        """
        try:
            response = self.client.get_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=key,
            )
            return response["Body"].read()
        except ClientError as e:
            logger.error("file_download_failed", key=key, error=str(e))
            raise

    async def get_presigned_url(
        self, key: str, expires_in: int = 3600
    ) -> str:
        """Generate a presigned URL for file access.

        Args:
            key: S3 key of the file.
            expires_in: URL expiration time in seconds.

        Returns:
            Presigned URL string.
        """
        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": settings.AWS_S3_BUCKET,
                    "Key": key,
                },
                ExpiresIn=expires_in,
            )
            return url
        except ClientError as e:
            logger.error("presigned_url_failed", key=key, error=str(e))
            raise

    async def delete_file(self, key: str) -> bool:
        """Delete a file from S3/MinIO.

        Args:
            key: S3 key of the file.

        Returns:
            True if deletion was successful.
        """
        try:
            self.client.delete_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=key,
            )
            logger.info("file_deleted", key=key)
            return True
        except ClientError as e:
            logger.error("file_delete_failed", key=key, error=str(e))
            return False

    async def file_exists(self, key: str) -> bool:
        """Check if a file exists in S3/MinIO."""
        try:
            self.client.head_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=key,
            )
            return True
        except ClientError:
            return False

    async def ensure_bucket_exists(self) -> None:
        """Create the S3 bucket if it doesn't exist."""
        try:
            self.client.head_bucket(Bucket=settings.AWS_S3_BUCKET)
        except ClientError:
            self.client.create_bucket(
                Bucket=settings.AWS_S3_BUCKET,
                CreateBucketConfiguration={
                    "LocationConstraint": settings.AWS_REGION,
                },
            )
            logger.info("bucket_created", bucket=settings.AWS_S3_BUCKET)


# Singleton instance
storage_service = StorageService()
