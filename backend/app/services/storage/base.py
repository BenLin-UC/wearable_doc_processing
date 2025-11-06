from abc import ABC, abstractmethod
from typing import BinaryIO, List, Dict, Optional
from datetime import timedelta


class CloudStorageProvider(ABC):
    """Abstract base class for cloud storage providers"""

    @abstractmethod
    def upload_file(self, local_path: str, remote_path: str, metadata: Optional[Dict] = None) -> str:
        """Upload file, return remote URL"""
        pass

    @abstractmethod
    def download_file(self, remote_path: str, local_path: str) -> None:
        """Download file to local path"""
        pass

    @abstractmethod
    def list_files(self, prefix: str, recursive: bool = False) -> List[Dict]:
        """List files with metadata"""
        pass

    @abstractmethod
    def delete_file(self, remote_path: str) -> bool:
        """Delete file"""
        pass

    @abstractmethod
    def generate_presigned_url(self, remote_path: str, expiration_seconds: int = 3600) -> str:
        """Generate time-limited public URL"""
        pass

    @abstractmethod
    def file_exists(self, remote_path: str) -> bool:
        """Check if file exists"""
        pass


class StorageError(Exception):
    """Storage operation error"""
    pass
