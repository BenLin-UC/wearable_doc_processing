from app.services.storage.base import CloudStorageProvider
from app.services.storage.s3 import AWSS3Provider
from app.config import settings


def get_storage_provider(organization_id: int = None) -> CloudStorageProvider:
    """
    Factory pattern: Return configured storage provider

    For MVP, always returns S3. In Phase 2, will check organization's
    storage_config to return appropriate provider (Dropbox, Azure, Box)
    """
    # MVP: Default to S3
    return AWSS3Provider()


# For future multi-provider support:
# def get_storage_provider(organization_id: int) -> CloudStorageProvider:
#     org = db.query(Organization).filter_by(id=organization_id).first()
#
#     if org.storage_provider == 'dropbox':
#         return DropboxProvider(access_token=decrypt(org.storage_credentials))
#     elif org.storage_provider == 'azure':
#         return AzureBlobProvider(...)
#     else:
#         return AWSS3Provider()
