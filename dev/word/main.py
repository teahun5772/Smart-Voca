# 2025-10-20 - 스마트 단어장 - 메인 애플리케이션 실행
# 파일 위치: main.py

import sys
import os

# 현재 디렉토리를 Python 경로에 추가 (임포트 오류 방지)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PyQt5.QtWidgets import QApplication
from config import LOG_PATH # <--- LOG_PATH 임포트 추가 (2번 오류 해결)
import config

from views.main_window import MainWindow
from database.db_connection import db_connection, ensure_word_table_schema
from utils.logger import get_logger # <--- initialize_logger 대신 get_logger 임포트 (1번 오류 해결)


def main():
    # 0. QApplication 인스턴스 생성
    # PyQt5 애플리케이션을 시작하고 이벤트 루프를 처리하는 핵심 객체입니다.
    try:
        app = QApplication(sys.argv)
    except NameError:
        # QApplication이 임포트되지 않은 경우의 임시 처리 (상단 임포트 필수)
        from PyQt5.QtWidgets import QApplication
        app = QApplication(sys.argv)

    # 1. 로거 초기화 (가장 먼저 실행)
    logger = get_logger()
    logger.info("로거 초기화 완료")
    logger.info(f"로그 파일: {LOG_PATH}")

    logger.info("==================================================")
    logger.info("Smart Vocabulary Builder 애플리케이션 시작")
    logger.info("==================================================")

    try:
        # 1.1. 필수 config 속성 확인 (DB_DIR 오류 방지)
        # 이전에 추가했던 코드 블록입니다.
        if not hasattr(config, 'DB_DIR'):
            logger.critical("애플리케이션 실행 중 치명적인 오류 발생: config 모듈에 'DB_DIR' 속성이 없습니다.")
            # config.py 파일 내용: {dir(config)} 로그는 디버깅을 위해 제거
            raise AttributeError("module 'config' has no attribute 'DB_DIR'")
        
        # 2. DB 연결 및 초기화 (테이블 생성)
        db_connection.initialize(config)
        logger.info("데이터베이스 초기화 완료")

        # 3. 메인 윈도우 생성 및 초기화
        main_window = MainWindow()
        logger.info("메인 윈도우 초기화 완료")
        
        # 4. 윈도우 표시 (GUI를 화면에 띄웁니다)
        main_window.show()
        logger.info("GUI 화면 표시 완료. 애플리케이션 실행 중.")
        
        # 5. PyQt5 이벤트 루프 시작
        # 이 부분이 없으면 창이 뜨자마자 프로그램이 종료됩니다.
        sys.exit(app.exec_())

    except AttributeError as e:
        logger.critical(f"애플리케이션 실행 중 치명적인 오류 발생: {e}")
        # 오류 상세는 이미 로깅되었으므로 간단히 표시
        print(f"[치명적 오류] {e}")
        print(f"로그 파일을 확인해주세요: {LOG_PATH}")
    except Exception as e:
        logger.critical(f"애플리케이션 실행 중 치명적인 오류 발생: {e}", exc_info=True)
        # 사용자에게 보여줄 친화적인 메시지 출력
        print(f"[치명적 오류] 예상치 못한 오류 발생. 로그 파일을 확인해주세요: {LOG_PATH}")
    finally:
        logger.info("==================================================")
        logger.info("Smart Vocabulary Builder 애플리케이션 종료")
        logger.info("==================================================")


if __name__ == '__main__':
    main()