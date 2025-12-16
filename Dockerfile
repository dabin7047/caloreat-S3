# 1.의존성 빌드를 전담하는 스테이지
FROM python:3.12-slim-bookworm AS builder

# 2.C확장 모듈 빌드에 필요한 패키지 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 3. 작업 디렉토리 설정
WORKDIR /app

# 4. 의존성 파일만 먼저 복사
COPY requirements.txt .
# 5. requirements.txt 기준으로 wheel 파일 생성
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt


# 6. 실제 서비스가 실행되는 최종 이미지
FROM python:3.12-slim-bookworm AS final

# 7. 런타임에 필요한 라이브러리만 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 8. 보안을 위해 non-root 유저 생성
RUN useradd -m app_user && mkdir -p /home/app_user/app && chown -R app_user:app_user /home/app_user

# 9. root -> 일반유저 전환
USER app_user
# 10. 애플리케이션 작업 디렉토리 설정
WORKDIR /home/app_user/app

# 11. 빌드 단계에서 생성한 wheel파일 복사
COPY --from=builder /wheels /wheels
# 12. wheel파일을 이용해 의존성 설치
RUN pip install --no-cache-dir /wheels/*

# 13. 사용자 로컬 bin 디렉토리를 PATH에 추가
ENV PATH="/home/app_user/.local/bin:${PATH}"

# 14. 애플리케이션 소스 코드 복사
COPY --chown=app_user:app_user ./app ./app
COPY --chown=app_user:app_user main.py .
COPY --chown=app_user:app_user alembic.ini .
COPY --chown=app_user:app_user ./alembic ./alembic
# 15. FastAPI가 사용하는 포트 노출
EXPOSE 8000

# 16. 컨테이너 실행 시 기본 명령어, uvicorn으로 앱 실행
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]