import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# Use 'db' if Dicer environment variable exists, otherwise fall back to 'localhost'
# Docker 환경변수가 있으면 db를 사용하고, 없으면 로컬 localhost를 사용하도록 기본값 설정
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "1234")
DB_NAME = os.getenv("POSTGRES_DB", "china_ai_db")

# Dynamically assembled PostgreSQL connection URL / 동적으로 조립된 PostgreSQL 연결 URL
DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:5432/{DB_NAME}"

# ========================================
# Async Engine & Session Factory Setup
# 비동기 엔진 및 세션 팩토리 구성
# ========================================
# create_async_engine: Initializes the database connectivity wrapper
# pool_pre_ping: Ensures connection liveness before executing queries to prevent stale connection errors
#
# create_async_engine: 비동기 DB 연결을 위한 코어 엔진을 초기화
# pool_pre_ping: 쿼리 실행 전 연결 유효성을 체크하여 끊어진 커넥션으로 인한 에러를 방지
engine = create_async_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
# AsyncSessionLocal: Factory to spawn isolated, non-blocking database transaction contexts
# AsyncSessionLocal: 개별 요청마다 독립적이고 논블로킹한 DB 트랜잭션 컨텍스트를 생성하는 팩토리
AsyncSessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)


# ========================================
# Declarative Base for ORM Models
# ORM 모델용 선언적 베이스 클래스
# ========================================
class Base(DeclarativeBase):
    """
    Base class for tracking and mapping SQLAlchemy database schemas
    SQLAlchemy가 데이터베이스 스키마를 추적하고 매핑하기 위한 기본 베이스 클래스
    """

    pass


# ========================================
# Dependency Injection: Database Session
# 의존성 주입: DB 세션 생명주기 관리
# ========================================
async def get_db():
    """
    Yields a scoped asynchronous database session for each incoming HTTP request
    Automatically closes the session context once the request-response cycle completes

    매 HTTP 요청마다 고유한 비동기 DB 세션을 생성하여 반환(Yield)
    요청-응답 사이클이 종료되면 자동으로 세션 컨텍스트를 닫고 자원을 반환
    """
    async with AsyncSessionLocal() as session:
        yield session
