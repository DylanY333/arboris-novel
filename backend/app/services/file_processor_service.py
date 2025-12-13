from __future__ import annotations

import io
import tempfile
from dataclasses import dataclass
from pathlib import Path
import os
from typing import Optional

from fastapi import HTTPException, UploadFile, status
try:  # pragma: no cover - 測試環境未安裝 python-docx 時的兼容處理
    from docx import Document  # type: ignore
except ImportError:  # pragma: no cover
    Document = None

try:  # pragma: no cover - 若測試環境未安裝 aiofiles，提供兼容
    import aiofiles  # type: ignore
except ImportError:  # pragma: no cover
    aiofiles = None

try:  # pragma: no cover - 运行环境未安装 python-magic 时的兜底
    import magic  # type: ignore
except ImportError:  # pragma: no cover
    magic = None


@dataclass
class ProcessedFile:
    text: str
    file_size: int
    file_format: str


class FileProcessorService:
    """统一的上传文件解析服务，负责输出标准化纯文本。"""

    SUPPORTED_FORMATS = {"txt", "md", "docx"}
    MAX_FILE_BYTES = 50 * 1024 * 1024  # 50 MB

    def __init__(self, temp_dir: Optional[Path] = None):
        self.temp_dir = temp_dir or Path(tempfile.gettempdir())

    async def process_uploaded_file(
        self,
        upload: UploadFile,
        *,
        format_hint: Optional[str] = None,
    ) -> ProcessedFile:
        """读取上传文件并返回纯文本与中继数据。"""
        content = await upload.read()
        await upload.seek(0)

        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="文件内容为空")
        if len(content) > self.MAX_FILE_BYTES:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="文件大小超过 50MB 限制")

        detected_format = format_hint or self._infer_format(upload, content)
        if detected_format not in self.SUPPORTED_FORMATS:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"暂不支持的文件类型：{detected_format or '未知'}")

        if detected_format == "txt":
            text = self.extract_text_from_txt(content)
        elif detected_format == "md":
            text = self.extract_text_from_md(content)
        elif detected_format == "docx":
            text = self.extract_text_from_docx(content)
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无法解析上传的文件")

        return ProcessedFile(text=text, file_size=len(content), file_format=detected_format)

    async def save_upload_temporarily(self, upload: UploadFile) -> Path:
        """将上传内容暂存到临时文件，返回路径。"""
        if aiofiles is None:
            raise RuntimeError("aiofiles 未安裝，無法暫存上傳文件")
        suffix = Path(upload.filename or "").suffix
        fd, temp_path = tempfile.mkstemp(suffix=suffix, dir=self.temp_dir)
        os.close(fd)
        temp_file = Path(temp_path)
        await upload.seek(0)
        async with aiofiles.open(temp_file, "wb") as f:
            while chunk := await upload.read(1024 * 1024):
                await f.write(chunk)
        await upload.seek(0)
        return temp_file

    @staticmethod
    def extract_text_from_txt(content: bytes, *, encoding: str = "utf-8") -> str:
        return content.decode(encoding, errors="ignore").strip()

    @staticmethod
    def extract_text_from_md(content: bytes) -> str:
        return FileProcessorService.extract_text_from_txt(content)

    @staticmethod
    def extract_text_from_docx(content: bytes) -> str:
        if Document is None:
            raise RuntimeError("python-docx 未安裝，無法解析 .docx 文件")
        document = Document(io.BytesIO(content))
        paragraphs = [para.text.strip() for para in document.paragraphs if para.text.strip()]
        return "\n".join(paragraphs)

    def _infer_format(self, upload: UploadFile, content: bytes) -> Optional[str]:
        filename = upload.filename or ""
        extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if extension in self.SUPPORTED_FORMATS:
            return extension

        if upload.content_type:
            if "text/markdown" in upload.content_type:
                return "md"
            if "text/plain" in upload.content_type:
                return "txt"
            if "application/vnd.openxmlformats-officedocument.wordprocessingml.document" in upload.content_type:
                return "docx"

        if magic:
            mime = magic.Magic(mime=True)  # type: ignore[attr-defined]
            detected = mime.from_buffer(content[:4096])
            if detected in {"text/plain"}:
                return "txt"
            if detected in {"application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}:
                return "docx"

        return extension or None
