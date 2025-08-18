from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from sqlalchemy.orm import Session
from pathlib import Path

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.application import Artifact
from app.core.config import settings
from app.core.storage import _get_s3

router = APIRouter()


@router.get("/{artifact_id}")
def get_artifact(
    *,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
    artifact_id: int,
):
    art = db.query(Artifact).filter(Artifact.id == artifact_id).first()
    if not art:
        raise HTTPException(status_code=404, detail="Artifact not found")
    # S3 path support
    if isinstance(art.file_path, str) and art.file_path.startswith("s3://"):
        if settings.STORAGE_TYPE != "s3" or not settings.S3_BUCKET:
            raise HTTPException(status_code=500, detail="S3 not configured")
        client = _get_s3()
        if not client:
            raise HTTPException(status_code=500, detail="S3 client unavailable")
        # parse key
        try:
            _, _, remainder = art.file_path.partition("s3://")
            bucket, _, key = remainder.partition("/")
            if not bucket or not key:
                raise ValueError("invalid s3 path")
            url = client.generate_presigned_url(
                ClientMethod='get_object',
                Params={'Bucket': bucket, 'Key': key},
                ExpiresIn=60,
            )
            return RedirectResponse(url)
        except Exception:
            raise HTTPException(status_code=500, detail="Failed to presign S3 URL")
    path = Path(art.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing")
    return FileResponse(path)
