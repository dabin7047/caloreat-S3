import os
from uuid import uuid4
from fastapi import UploadFile, HTTPException

from app.services.file_manager import FileManager
from app.clients.s3_client import S3Client


class UploadService:
    """
    업로드 흐름 서비스

    - 상태 없음 → staticmethod
    - FileManager / S3Client는 기존 코드 그대로 사용
    """

    @staticmethod
    async def upload_image(file: UploadFile) -> dict:
        # 1.파일 검증
        if not file or not file.filename:
            raise HTTPException(status_code=400, detail="업로드할 파일이 없습니다.")

        if not (file.content_type or "").startswith("image/"):
            raise HTTPException(status_code=400, detail="이미지 파일만 업로드 가능합니다.")

        # 2.파일 바이트 읽기
        image_bytes = await file.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="빈 파일입니다.")

        # 3.확장자 추출
        _, ext = os.path.splitext(file.filename)
        ext = ext if ext else ".jpg"

        # 4.UUID 기반 파일명 생성
        image_id = str(uuid4())
        filename = f"{image_id}{ext}"

        # 5.임시 파일 저장 (FileManager.save_tmp_image 호출)
        tmp_path = await FileManager.save_tmp_image(
            image_data=image_bytes,
            filename=filename,
        )

        try:
            # 6.S3 업로드
            # object_name 은 S3 key (폴더처럼 보이는 prefix)
            object_name = f"raw/{filename}"
            image_url = S3Client.upload_file(tmp_path, object_name)

        finally:
            # 7.임시 파일 삭제 (성공/실패와 무관)
            await FileManager.delete_tmp_image(tmp_path)

        # 업로드 결과 반환
        return {
            "message": "S3 업로드 성공",
            "image_id": image_id,
            "image_url": image_url,
        }