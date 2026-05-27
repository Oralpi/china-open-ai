# ==================================================
# Install build tools and compile heavy python packages
# 컴파일러를 탑재하여 무거운 파이썬 패키지 빌드 수행
# ==================================================
FROM python:3.14-slim AS builder

# Set the working directory inside the container to /app
# 컨테이너 내부의 작업 디렉토리를 /app으로 고정
WORKDIR /app

# Install compiler tools required only during the build phase
# 패키지 컴파일 시에만 일시적으로 필요한 리눅스 필드 도구들을 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 의존성 설치 파일들을 먼저 복사하여 도커 캐시 효율성 극대화
# Copy dependency files first to maximize Docker cache efficiency
COPY requirements.txt .

# Build python wheels into a local wheels directory to strip down installer caches
# 설치 캐시를 남기지 않고 순수 파이썬 바이너리(wheels)만 전용 폴더에 빌드
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# ==================================================
# Discard build tools, copy pure execution assets for ultra-slim deployment
# 찌꺼기 도구를 전부 버리고 순수 실행 결과물만 담아 초경량화 배포
# ==================================================
FROM python:3.14-slim AS runner

WORKDIR /app

# Install ONLY 'curl' for Docker Engine Healthcheck. No build tools present here.
# 자가 치유 헬스체크에 필요한 'curl'만 깔끔하게 설치하고 컴파일러는 흔적도 없이 배제.
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy compiled python packages from the builder stage and install them cleanly
# 1단계 빌더 컨테이너에서 구워진 파이썬 패키지 파일들만 쏙 빼와서 복사 설치
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .

RUN pip install --no-cache-dir /wheels/*

# 프로젝트의 모든 소스코드와 로컬 폴더들을 컨테이너 내부로 복사
# Copy all source codes and local folders into the container
COPY . .

# FastAPI 기본 구동 포트인 8000번을 외부 통신용으로 개발
# Expose port 8000, the default port for FastAPI, for external communication
EXPOSE 8000

# 컨테이너가 켜질 때 Uvicorn 서버를 비동기 모드로 자동 실행
# Automatically run Uvicorn server in async mode when container starts
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]