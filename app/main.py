import os
import json
import httpx
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.logger import logger
from app.database import engine, Base, get_db
from app.models import ChatLog
from app.rag import get_retriever

# Read Ollama host address from environment variables to connect outside the container
# Docker 컨테이너 외부(호스트 PC)의 Ollama와 통신하기 위한 IP 환경변수 처리
# Default is 'localhost' for local setup, and switches to host-gateway inside Docker
# 기본값은 로컬 구동용 'localhost'이며, 도커 내부에서는 컴포넌트가 지정한 호스트 게이트웨이 주소로 변경
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost")
OLLAMA_API_URL = f"http://{OLLAMA_HOST}:11434/api/generate"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Async lifecycle manager controlling actions on FastAPI startup and shutdown
    FastAPI 애플리케이션의 시작과 종료 시점을 제어하는 수명 주기 비동기 함수
    """

    logger.info("Starting application lifespan initialization...")
    logger.info("애플리케이션 수명 주기 초기화 시작 중...")

    # Initialize DB connection and tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    logger.info("Disposing database connection pool safely on shutdown.")
    logger.info("서버 종료에 따른 DB 커넥션 풀 자원을 안전하게 반납합니다.")

    # Dispose engine resources safely / 커넥션 퓰 자원 반납
    await engine.dispose()


# Initialize Backend App with Lifespan / 비동기 인프라를 탑재한 백엔드 앱 초기화
app = FastAPI(title="2026 China Open-AI Mission Critical Backend", lifespan=lifespan)

# Global Cors middleware configuration to prevent cross-origin issues
# CORS 크로스 도메인 이슈 방지를 위한 미들웨어 보안 전역 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    """
    Validation model for client requests / 클라이언트 데이터 검증 모델
    """

    user_input: str


@app.get("/api/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Verifies if both the FastAPI server and PostgreSQL container are perfectly responsive
    백엔드 서버뿐만 아니라 데이터베이스 가동 상태까지 1ms 내로 검증하는 건강검진 API
    """
    try:
        # Verify database connection status instantly / DB 연결 상태 초고속 확인
        await db.execute(select(1))

        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        logger.error(f"Health Check Failed: Database error -> {str(e)}")
        logger.error(f"시스템 건강검진 실패: DB 통신 불능 -> {str(e)}")

        raise HTTPException(status_code=500, detail="Database unresponsive")


async def stream_and_log_ollama(prompt: str, db: AsyncSession):
    """
    Core generator that retrieves RAG context, streams from Ollama, and asynchronously logs to PostgreSQL
    RAG 컨텍스트를 조회하고, Ollama와 스트리밍 통신 후 PostgreSQL에 비동기로 로깅하는 핵심 제너레이터
    """

    logger.info(f"Received chat request prompt length: {len(prompt)}")
    logger.info(f"새로운 채팅 요청 수신됨. 프롬프트 글자 수: {len(prompt)}")

    # Restore last 1 chat turns for context memory / 예전 대화 내용 왕복 1턴 복원 (컨텍스트 메모리 작동)
    result = await db.execute(select(ChatLog).order_by(ChatLog.id.desc()).limit(1))
    recent_logs = result.scalars().all()

    recent_logs.reverse()

    # Retrieve vector knowledge (RAG Pipeline active) / 벡터 디비 지식 검색 (RAG 파이프라인 가동)
    try:
        retriever = get_retriever()
        retriever.search_kwargs = {"k": 1}
        retrieved_docs = await retriever.ainvoke(prompt)
        rag_context = "\n".join([doc.page_content for doc in retrieved_docs])

        logger.info("RAG Vector database context retrieval successful.")
        logger.info("RAG 벡터 데이터베이스로부터 지식 컨텍스트 조회 성공.")
    except Exception as e:
        logger.error(f"Vector DB Retrieval Failed: {str(e)}")
        logger.error(f"벡터 디비 지식 조회 중 장애 발생: {str(e)}")

        rag_context = ""

    # China-oriented Prompt Engineering with strict Korean response constraint
    # 중국 지향적 프롬프트 엔지니어링 및 한국어 강제 제약 주입
    system_prompt = f"""
    당신은 중국 이커머스 AI입니다. 한국어로만 답변하세요.
    [참고 자료]
    {rag_context}
    """
    # Align token structures using ChatML standard format / ChatML 포맷으로 텍스트 토큰 구조 정렬
    chatml_prompt = f"<|im_start|>system\n{system_prompt}<|im_end|>\n"

    for log in recent_logs:
        chatml_prompt += f"<|im_start|>user\n{log.user_question}<|im_end|>\n"
        chatml_prompt += f"<|im_start|>assistant\n{log.ai_answer}<|im_end|>\n"

    chatml_prompt += f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
    # Setup payload for Ollama / Ollama 데이터 구조 가공
    payload = {"model": "qwen2.5:1.5b", "prompt": chatml_prompt, "stream": True}
    full_response = ""

    # Disable client timeout to handle heavy token processing latency
    # 타임아웃을 해제하여 거대 컨텍스트 모델 연산 대기 처리
    async with httpx.AsyncClient(timeout=None) as client:
        try:
            async with client.stream("POST", OLLAMA_API_URL, json=payload) as response:
                if response.status_code != 200:
                    logger.error(
                        f"Ollama responded with non-200 status: {response.status_code}"
                    )
                    logger.error(
                        f"Ollama 인프라가 200 이외의 오동작 코드를 반환함: {response.status_code}"
                    )

                    yield f"data: {json.dumps({'error': 'Ollama connection failed'})}\n\n"

                    return

                async for line in response.aiter_lines():
                    if line:
                        data = json.loads(line)
                        token = data.get("response", "")
                        done = data.get("done", False)
                        full_response += token

                        # Relay real-time SSE stream to frontend / 프론트엔드로 실시간 SSE 이벤트 스트림 중계
                        yield f"data: {json.dumps({'token': token, 'done': done}, ensure_ascii=False)}\n\n"
        except Exception as e:
            logger.critical(f"Critical Network proxy exception to Ollama: {str(e)}")
            logger.critical(f"Ollama 대형 네트워크 프록시 통신 파괴 발생: {str(e)}")

            yield f"data: {json.dumps({'error': f'Network proxy error: {str(e)}'})}\n\n"

            return

    # Commit logs to PostgreSQL permanently / 유저 질문과 AI 최종 답변 데이터베이스 영구 적재
    try:
        new_log = ChatLog(user_question=prompt, ai_answer=full_response)

        db.add(new_log)
        await db.commit()
        logger.info("Successfully committed chat history interaction to PostgreSQL.")
        logger.info(
            "성공적으로 유저 대화 기록을 PostgreSQL 데이터베이스에 영구 적재했습니다."
        )
    except Exception as e:
        logger.error(f"Database transaction commit transaction failed: {str(e)}")
        logger.error(f"데이터베이스 트랜잭션 적재 처리 중 실패 원인: {str(e)}")
        await db.rollback()


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    Real-time AI Chat Stream API / 실시간 AI 대화 중계 API
    """

    try:
        return StreamingResponse(
            stream_and_log_ollama(request.user_input, db),
            media_type="text/event-stream",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/history")
async def get_chat_history(db: AsyncSession = Depends(get_db)):
    """
    Retrieve past logs from PostgreSQL / Postgresql 과거 로그 복원 API
    """

    try:
        result = await db.execute(select(ChatLog).order_by(ChatLog.id.asc()).limit(50))
        logs = result.scalars().all()
        history = []

        for log in logs:
            history.append({"role": "user", "content": log.user_question})
            history.append({"role": "ai", "content": log.ai_answer})

        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
