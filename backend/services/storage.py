"""
Azure Blob Storage service with local filesystem fallback.
Generates thumbnails using Pillow.
"""

import os, uuid, io
from PIL import Image, ImageOps
from config import cfg


class StorageService:
    def __init__(self):
        self.use_azure = bool(cfg.AZURE_STORAGE_CONNECTION_STRING)
        if self.use_azure:
            from azure.storage.blob import BlobServiceClient
            self._client = BlobServiceClient.from_connection_string(cfg.AZURE_STORAGE_CONNECTION_STRING)
            self._ensure_containers()
            print("✅ Azure Blob Storage connected")
        else:
            print("⚠️  Azure Blob not configured — using local storage")

    def _ensure_containers(self):
        for name in [cfg.AZURE_BLOB_CONTAINER, cfg.AZURE_THUMB_CONTAINER]:
            try:
                self._client.get_container_client(name).create_container(public_access="blob")
            except Exception:
                pass

    def _make_thumbnail(self, data: bytes) -> bytes:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.thumbnail((400, 400), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=82, optimize=True)
        return buf.getvalue()

    def _dimensions(self, data: bytes):
        try:
            img = Image.open(io.BytesIO(data))
            return img.size
        except Exception:
            return 0, 0

    def upload(self, data: bytes, filename: str, content_type: str):
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "jpg"
        name = f"{uuid.uuid4()}.{ext}"
        thumb_name = f"thumb_{uuid.uuid4()}.jpg"
        thumb_data = self._make_thumbnail(data)
        w, h = self._dimensions(data)

        if self.use_azure:
            acct = self._client.account_name
            self._client.get_blob_client(cfg.AZURE_BLOB_CONTAINER, name).upload_blob(data, overwrite=True)
            self._client.get_blob_client(cfg.AZURE_THUMB_CONTAINER, thumb_name).upload_blob(thumb_data, overwrite=True)
            img_url   = f"https://{acct}.blob.core.windows.net/{cfg.AZURE_BLOB_CONTAINER}/{name}"
            thumb_url = f"https://{acct}.blob.core.windows.net/{cfg.AZURE_THUMB_CONTAINER}/{thumb_name}"
        else:
            os.makedirs("uploads/photos", exist_ok=True)
            os.makedirs("uploads/thumbnails", exist_ok=True)
            with open(f"uploads/photos/{name}", "wb") as f: f.write(data)
            with open(f"uploads/thumbnails/{thumb_name}", "wb") as f: f.write(thumb_data)
            img_url   = f"/uploads/photos/{name}"
            thumb_url = f"/uploads/thumbnails/{thumb_name}"

        return img_url, thumb_url, name, w, h

    def delete(self, blob_name: str):
        if self.use_azure:
            try:
                self._client.get_blob_client(cfg.AZURE_BLOB_CONTAINER, blob_name).delete_blob()
            except Exception:
                pass


storage_svc = StorageService()
