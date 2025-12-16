from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.upload_service import UploadService

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)


@router.post("/image")
async def upload_image(file: UploadFile = File(...)):
    """
    이미지 업로드 API (S3)

    [왜 이렇게 설계했는가]
    - 라우터는 HTTP 계층
    - 업로드 세부 구현을 알 필요 없음
    - 서비스 계층으로 바로 위임
    """

    # 파일 존재 여부 최소 검증
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="파일이 없습니다.")

    # 이미지 여부 1차 체크
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400, detail="이미지 파일만 업로드 가능합니다.")

    try:
        # staticmethod 기반 서비스 호출
        return await UploadService.upload_image(file)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    