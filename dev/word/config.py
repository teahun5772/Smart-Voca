# 2025-10-20 - 스마트 단어장 - 환경 설정 파일
# 파일 위치: config.py

import os

# 1. 경로 설정
# 현재 실행 파일(main.py)의 디렉토리를 BASE_DIR로 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 데이터베이스 경로
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'vocabulary.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schema.sql')

# 로그 경로
LOG_DIR = os.path.join(BASE_DIR, 'logs')
LOG_FILE = 'app_log.txt'
LOG_PATH = os.path.join(LOG_DIR, LOG_FILE) # <--- LOG_PATH 정의 추가

# 2. 애플리케이션 설정
APP_TITLE = "Smart Vocabulary Builder 💡"
APP_VERSION = "1.0"

# 3. 로깅 설정
# DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = 'INFO' 

# 4. 학습 관련 설정
DEFAULT_WORD_COUNT = 20 # 플래시 카드 학습 시 기본 단어 수
MAX_MASTERY_LEVEL = 5   # 최대 숙련도 레벨


# --- 데이터베이스 설정 ---
DB_NAME = "vocab_builder.db"
DB_DIR = "data"