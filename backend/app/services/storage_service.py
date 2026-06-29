import os
import aiofiles
from abc import ABC, abstractmethod
from typing import Optional
from app.config import settings

class StorageService(ABC):
    @abstractmethod
    async def upload_file(self, file_name: str, file_data: bytes, user_id: str) -> str:
        pass
    
    @abstractmethod
    async def download_file(self, file_path: str) -> bytes:
        pass

    @abstractmethod
    async def delete_file(self, file_path: str) -> bool:
        pass

class LocalStorageService(StorageService):
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir, exist_ok=True)
            
    async def upload_file(self, file_name: str, file_data: bytes, user_id: str) -> str:
        user_dir = os.path.join(self.base_dir, str(user_id))
        if not os.path.exists(user_dir):
            os.makedirs(user_dir, exist_ok=True)
            
        file_path = os.path.join(user_dir, file_name)
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_data)
        return file_path
        
    async def download_file(self, file_path: str) -> bytes:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        async with aiofiles.open(file_path, 'rb') as f:
            return await f.read()

    async def delete_file(self, file_path: str) -> bool:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

class AzureBlobStorageService(StorageService):
    def __init__(self, connection_string: str, container_name: str):
        from azure.storage.blob.aio import BlobServiceClient
        self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self.container_name = container_name
        
    async def _ensure_container_exists(self):
        container_client = self.blob_service_client.get_container_client(self.container_name)
        if not await container_client.exists():
            await container_client.create_container()

    async def upload_file(self, file_name: str, file_data: bytes, user_id: str) -> str:
        await self._ensure_container_exists()
        blob_name = f"{user_id}/{file_name}"
        blob_client = self.blob_service_client.get_blob_client(container=self.container_name, blob=blob_name)
        await blob_client.upload_blob(file_data, overwrite=True)
        return f"azure://{self.container_name}/{blob_name}"

    async def download_file(self, file_path: str) -> bytes:
        if not file_path.startswith(f"azure://{self.container_name}/"):
            raise ValueError("Invalid Azure blob path")
        blob_name = file_path.replace(f"azure://{self.container_name}/", "")
        blob_client = self.blob_service_client.get_blob_client(container=self.container_name, blob=blob_name)
        stream = await blob_client.download_blob()
        return await stream.readall()

    async def delete_file(self, file_path: str) -> bool:
        if not file_path.startswith(f"azure://{self.container_name}/"):
            return False
        blob_name = file_path.replace(f"azure://{self.container_name}/", "")
        blob_client = self.blob_service_client.get_blob_client(container=self.container_name, blob=blob_name)
        await blob_client.delete_blob()
        return True

def get_storage_service() -> StorageService:
    if settings.STORAGE_PROVIDER == "azure":
        return AzureBlobStorageService(
            connection_string=settings.AZURE_STORAGE_CONNECTION_STRING,
            container_name=settings.AZURE_CONTAINER_NAME
        )
    else:
        return LocalStorageService(base_dir=settings.UPLOAD_DIR)

storage_service = get_storage_service()
