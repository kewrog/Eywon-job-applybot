from __future__ import annotations
import os
from pathlib import Path
from typing import Tuple, Optional

from app.core.config import settings

_s3_client = None
def _get_s3():
    global _s3_client
    if _s3_client is not None:
        return _s3_client
    try:
        import boto3  # type: ignore
    except Exception:
        return None
    session = boto3.session.Session(
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        region_name=settings.S3_REGION,
    )
    _s3_client = session.client("s3", endpoint_url=settings.S3_ENDPOINT_URL) if settings.S3_ENDPOINT_URL else session.client("s3")
    return _s3_client


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def artifacts_dir(user_id: int, application_id: int) -> Path:
    base = Path(settings.STORAGE_PATH)
    path = base / "artifacts" / str(user_id) / str(application_id)
    ensure_dir(path)
    return path


def write_text_file(path: Path, content: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return str(path)


def upload_file_s3(local_path: Path, key: str) -> Optional[str]:
    """Upload a file to S3 if configured; return s3 URL or None on failure/not configured."""
    if settings.STORAGE_TYPE != "s3" or not settings.S3_BUCKET:
        return None
    client = _get_s3()
    if not client:
        return None
    try:
        client.upload_file(str(local_path), settings.S3_BUCKET, key)
        return f"s3://{settings.S3_BUCKET}/{key}"
    except Exception:
        return None

