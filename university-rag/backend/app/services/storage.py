"""
Backblaze B2 storage service.
Handles file uploads and URL generation with async wrappers.
"""

from __future__ import annotations
import asyncio
import hashlib
import mimetypes
from functools import lru_cache
from pathlib import Path
from typing import Tuple

import b2sdk.v2 as b2
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class B2StorageService:
    """Wraps b2sdk with async-friendly methods."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._api: b2.B2Api | None = None
        self._bucket: b2.Bucket | None = None

    def _get_api(self) -> b2.B2Api:
        if self._api is None:
            info = b2.InMemoryAccountInfo()
            api = b2.B2Api(info)
            api.authorize_account(
                "production",
                self._settings.b2_application_key_id,
                self._settings.b2_application_key,
            )
            self._api = api
            logger.info("B2 authorized successfully")
        return self._api

    def _get_bucket(self) -> b2.Bucket:
        if self._bucket is None:
            self._bucket = self._get_api().get_bucket_by_name(
                self._settings.b2_bucket_name
            )
        return self._bucket

    async def upload_file(
        self,
        file_bytes: bytes,
        destination_name: str,
        content_type: str = "application/octet-stream",
    ) -> Tuple[str, str]:
        """
        Upload bytes to B2.
        Returns (file_id, download_url).
        """
        loop = asyncio.get_running_loop()

        def _upload() -> Tuple[str, str]:
            bucket = self._get_bucket()
            file_info = bucket.upload_bytes(
                data_bytes=file_bytes,
                file_name=destination_name,
                content_type=content_type,
                file_infos={},
            )
            download_url = self._get_api().get_download_url_for_fileid(
                file_info.id_
            )
            return file_info.id_, download_url

        file_id, url = await loop.run_in_executor(None, _upload)
        logger.info("Uploaded to B2", file_id=file_id, name=destination_name)
        return file_id, url

    async def delete_file(self, file_id: str, file_name: str) -> None:
        loop = asyncio.get_running_loop()

        def _delete() -> None:
            self._get_api().delete_file_version(file_id, file_name)

        await loop.run_in_executor(None, _delete)
        logger.info("Deleted from B2", file_id=file_id)


@lru_cache(maxsize=1)
def get_b2_service() -> B2StorageService:
    return B2StorageService()