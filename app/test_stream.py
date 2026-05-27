import asyncio
import httpx
import json


async def main():
    """
    Simulates a Frontend client by sending a request to the FastAPI backend and printing the streamed AI response tokens in real-time

    프론트엔드 클라이언트를 시뮬레이션하여 FastAPI 벡엔드에 요청을 보내고, 실시간으로 수신되는 AI 답변 토큰을 터미널에 즉시 출력
    """
    # Target URL and JSON payload for testing the streaming API
    # 스트리밍 API 검증을 위한 타켓 주소 및 JSON 요청 바디 데이터
    url = "http://127.0.0.1:8000/api/chat/stream"
    payload = {
        "user_input": "중국 시장 진출 시 로컬 LLM 인프라가 필수인 이유를 한 문장으로 말해줘."
    }

    print("Connectin to local FastAPI streaming server...\n")
    print("로컬 FastAPI 스트리밍 서버에 연결 중...\n")

    # Establilsh a non-blocking asynchronous HTTP client
    # 비동기 HTTP 클라이언트를 생성하여 백엔드 서버와 세션 연결
    async with httpx.AsyncClient(timeout=60.0) as client:
        # Open a POST request stream to receive chunked data
        # POST 방식으로 스트림 연결을 오픈하여 청크(Chink) 데이터를 수신할 준비
        async with client.stream("POST", url, json=payload) as response:
            # Process incoming network lines asynchronously
            # 서버가 한 줄씩 던져주는 스트림 데이터를 비동기적으로 반복 수신
            async for line in response.aiter_lines():
                # Filter rows conforming to the W3C Server-Sent Events (SSE) standard
                # W3C SSE 표준 규격인 'data:'로 시작하는 행만 필터링
                if line.startswith("data:"):
                    try:
                        # Extract and parse the pure JSON string from the SSE data prefix
                        # 'data': 접두사를 제거하고 순수 JSON 문자열만 추출하여 파싱
                        json_str = line.replace("data:", "".strip())
                        data = json.loads(json_str)
                        # Extract the atomic token and the streaming status flag
                        # 개별 글자 토큰과 스트리밍 종류 여부 플래그 추출
                        token = data.get("token", "")

                        # Print tokens instantly to simulate typing effects without buffering
                        # 버퍼링과 줄바꿈 없이 토큰을 화면에 즉시 출력하여 타이핑 효과 구현
                        print(token, end="", flush=True)
                    except Exception:
                        # Pass any partial parsing errors or heartbeat pulses gracefully
                        # 파싱 에서나 서버 킵얼라이브(Heartbeat) 신호는 예외 처리 후 통과
                        pass

    print("\n\nStreaming verification completed!")
    print("\n\n스트리밍 검증 완료!")


if __name__ == "__main__":
    # Execute the asynchronous main loop
    # 비동기 메인 이벤트 루프 구동
    asyncio.run(main())
