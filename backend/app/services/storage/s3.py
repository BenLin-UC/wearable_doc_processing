import boto3
from botocore.exceptions import ClientError
from typing import Dict, List, Optional
from app.services.storage.base import CloudStorageProvider, StorageError
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class AWSS3Provider(CloudStorageProvider):
    def __init__(self, bucket_name: str = None, region: str = None):
        self.bucket = bucket_name or settings.AWS_S3_BUCKET
        self.region = region or settings.AWS_REGION

        # Initialize S3 client
        self.s3_client = boto3.client(
            's3',
            region_name=self.region,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )

        logger.info(f"Initialized S3 provider: bucket={self.bucket}, region={self.region}")

    def upload_file(self, local_path: str, remote_path: str, metadata: Optional[Dict] = None) -> str:
        """Upload file to S3"""
        extra_args = {
            'ServerSideEncryption': 'AES256',
            'StorageClass': 'STANDARD'
        }

        if metadata:
            extra_args['Metadata'] = {k: str(v) for k, v in metadata.items()}

        try:
            self.s3_client.upload_file(
                Filename=local_path,
                Bucket=self.bucket,
                Key=remote_path,
                ExtraArgs=extra_args
            )

            url = f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{remote_path}"
            logger.info(f"Uploaded file to S3: {remote_path}")
            return url

        except ClientError as e:
            logger.error(f"S3 upload failed: {e}")
            raise StorageError(f"S3 upload failed: {e}")

    def download_file(self, remote_path: str, local_path: str) -> None:
        """Download file from S3"""
        try:
            self.s3_client.download_file(
                Bucket=self.bucket,
                Key=remote_path,
                Filename=local_path
            )
            logger.info(f"Downloaded file from S3: {remote_path}")

        except ClientError as e:
            logger.error(f"S3 download failed: {e}")
            raise StorageError(f"S3 download failed: {e}")

    def list_files(self, prefix: str, recursive: bool = False) -> List[Dict]:
        """List files in S3 bucket"""
        delimiter = '' if recursive else '/'

        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket,
                Prefix=prefix,
                Delimiter=delimiter
            )

            files = []
            for obj in response.get('Contents', []):
                files.append({
                    'name': obj['Key'],
                    'size': obj['Size'],
                    'modified_date': obj['LastModified'],
                    'etag': obj['ETag']
                })

            return files

        except ClientError as e:
            logger.error(f"S3 list failed: {e}")
            raise StorageError(f"S3 list failed: {e}")

    def delete_file(self, remote_path: str) -> bool:
        """Delete file from S3"""
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket,
                Key=remote_path
            )
            logger.info(f"Deleted file from S3: {remote_path}")
            return True

        except ClientError as e:
            logger.error(f"S3 delete failed: {e}")
            return False

    def generate_presigned_url(self, remote_path: str, expiration_seconds: int = 3600) -> str:
        """Generate presigned URL for temporary access"""
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket, 'Key': remote_path},
                ExpiresIn=expiration_seconds
            )
            return url

        except ClientError as e:
            logger.error(f"S3 presigned URL generation failed: {e}")
            raise StorageError(f"S3 presigned URL generation failed: {e}")

    def file_exists(self, remote_path: str) -> bool:
        """Check if file exists in S3"""
        try:
            self.s3_client.head_object(Bucket=self.bucket, Key=remote_path)
            return True
        except ClientError:
            return False
