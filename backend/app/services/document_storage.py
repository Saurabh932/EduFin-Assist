import hashlib
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import PROJECT_ROOT, settings


ALLOWED_EXTENSIONS = {".pdf", ".docx"}

ALLOWED_CONTENT_TYPES = {
    ".pdf": {"application/pdf"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    },
}


def get_storage_directory(storage_dir: str | None = None) -> Path:
    directory = Path(storage_dir or settings.storage_dir)

    if not directory.is_absolute():
        directory = PROJECT_ROOT / directory

    directory.mkdir(parents=True, exist_ok=True)
    return directory.resolve()


async def read_and_validate_upload(
    file: UploadFile,
) -> tuple[bytes, str, str]:
    original_filename = Path(file.filename or "").name.strip()

    if not original_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A valid filename is required.",
        )

    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only PDF and DOCX files are currently supported.",
        )

    if file.content_type not in ALLOWED_CONTENT_TYPES[extension]:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="File content type does not match the supported format.",
        )

    max_size = settings.max_upload_size_mb * 1024 * 1024
    content = bytearray()

    while chunk := await file.read(1024 * 1024):
        content.extend(chunk)

        if len(content) > max_size:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"Maximum upload size is {settings.max_upload_size_mb} MB.",
            )

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )

    file_bytes = bytes(content)

    if extension == ".pdf" and not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is not a valid PDF.",
        )

    if extension == ".docx":
        import io
        import zipfile

        try:
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
                if "word/document.xml" not in archive.namelist():
                    raise ValueError("Missing Word document content.")
        except (zipfile.BadZipFile, ValueError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded file is not a valid DOCX document.",
            )

    sha256 = hashlib.sha256(file_bytes).hexdigest()

    return file_bytes, original_filename, sha256


def save_document(
    file_bytes: bytes,
    extension: str,
    storage_dir: str | None = None,
) -> tuple[str, str]:
    storage_directory = get_storage_directory(storage_dir)

    stored_filename = f"{uuid.uuid4().hex}{extension}"
    destination = (storage_directory / stored_filename).resolve()

    if destination.parent != storage_directory:
        raise ValueError("Invalid storage destination.")

    destination.write_bytes(file_bytes)

    return stored_filename, str(destination)



def delete_document_file(
    storage_path: str,
    storage_dir: str | None = None,
) -> None:
    storage_directory = get_storage_directory(storage_dir)
    path = Path(storage_path).resolve()

    if path.parent != storage_directory:
        raise ValueError(
            "Refusing to delete a file outside document storage."
        )

    path.unlink(missing_ok=True)
