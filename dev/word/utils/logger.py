# 2025-10-27 - 스마트 단어장 - 로깅 유틸리티 모듈
# 파일 위치: utils/logger.py
# 목적: 애플리케이션 전반에 걸쳐 일관된 로깅 시스템 제공 (N1: 오류 로깅 요구사항 충족)

import logging
import logging.handlers
import os
import sys

# --- 전역 상수 설정 ---
LOGGER_NAME = 'SmartVocabBuilder'
LOG_DIR = 'logs'
LOG_FILE = os.path.join(LOG_DIR, 'app_log.txt')

# --- 로거 초기화 함수 (main.py에서 단 1회 호출) ---
def initialize_logger(config=None):
    """
    애플리케이션 시작 시 로거를 초기화하고 핸들러를 설정합니다.
    config 인수는 필요에 따라 확장성을 위해 유지됩니다.
    """
    # 1. 로그 디렉토리 생성
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)

    # 2. 로거 인스턴스 설정
    logger = logging.getLogger(LOGGER_NAME)
    
    # CRITICAL 오류 메시지도 출력되도록 최저 레벨 설정
    logger.setLevel(logging.DEBUG) 

    # 3. 핸들러 중복 설정 방지
    if logger.handlers:
        # 이미 핸들러가 설정되어 있다면 기존 로거 인스턴스 반환 (재초기화 방지)
        return logger

    # 4. 포맷터 설정
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # 5. 콘솔 핸들러 (StreamHandler)
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setLevel(logging.INFO) # 콘솔은 INFO 레벨 이상만 출력
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    # 6. 파일 핸들러 (TimedRotatingFileHandler: 자정마다 로테이션)
    file_handler = logging.handlers.TimedRotatingFileHandler(
        filename=LOG_FILE,
        when='midnight',
        interval=1,
        backupCount=7,  # 7일치 로그 보관
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG) # 파일에는 DEBUG 레벨까지 모두 기록
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    logger.info("로거 초기화 완료")
    logger.info(f"로그 파일: {os.path.abspath(LOG_FILE)}")
    
    return logger

# --- 로거 인스턴스 접근 함수 (다른 모듈에서 사용) ---
def get_logger():
    """
    이미 초기화된 로거 인스턴스를 반환합니다. 
    이 함수는 main_window.py와 같은 다른 모듈에서 사용됩니다.
    """
    return logging.getLogger(LOGGER_NAME)