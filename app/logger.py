import os
import logging
from logging.handlers import RotatingFileHandler

# Create a directory dedicated for storing production log files
# 프로덕션 로그 파일들을 안전하게 보관할 전용 디렉토리를 생성
LOG_DIR = "logs"

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Define strict enterprise-grade log message format tracing file names and line numbers
# 파일명과 정확한 에러 라인 번호까지 추적하는 엔터프라이즈급 표준 로그 포맷을 정의
LOG_FORMAT = "[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
# Initialize the root logger configuration
# 루트 로거 설정을 초기화
logger = logging.getLogger("china_ai_logger")

logger.setLevel(logging.INFO)

# Stream Handler: For real-time container log tracking via standard output
# 스트림 핸들러: 표준 출력을 통해 도커 컨테이너 로그를 실시간 모니터링하기 위한 설정
stream_handler = logging.StreamHandler()

stream_handler.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))
logger.addHandler(stream_handler)

# Rotating File Handler: Keep logs safe, split files at 5MB, maintain last 5 backup files
# 로테이팅 파일 핸들러: 디스크 고갈을 막기 위해 파일당 5MB 규격으로 쪼개며 최대 5개까지 백업 유지
file_handler = RotatingFileHandler(
    os.path.join(LOG_DIR, "production.log"),
    maxBytes=5 * 1024 * 1024,
    backupCount=5,
    encoding="utf-8",
)

file_handler.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))
logger.addHandler(file_handler)
logger.info("Production structured logging system initialized successfully.")
logger.info("프로덕션 구조화 로깅 시스템이 성공적으로 초기화되었습니다.")
