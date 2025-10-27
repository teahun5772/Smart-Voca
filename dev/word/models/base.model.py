# 2025-10-20 - 스마트 단어장 - 기본 모델 클래스
# 파일 위치: models/base_model.py

import sqlite3
from database.db_connection import db_connection
# 절대 경로 임포트 강제
from utils.logger import logger
from typing import Optional

class BaseModel:
    """
    모든 데이터 모델이 상속받는 기본 클래스.
    DB 연결 및 커서 접근을 제공합니다.
    """
    def __init__(self, table_name: str):
        self._conn: Optional[sqlite3.Connection] = None
        self._cursor: Optional[sqlite3.Cursor] = None
        self.table_name = table_name
        self._get_db_access()

    def _get_db_access(self):
        """DB 연결과 커서를 가져옵니다."""
        try:
            # db_connection은 main.py에서 초기화되었음
            self._conn = db_connection.get_connection()
            self._cursor = db_connection.get_cursor()
        except ConnectionError as e:
            logger.critical(f"DB 연결 실패: {e}", exc_info=True)
            # 애플리케이션의 핵심이므로 예외를 다시 발생시켜 종료 유도
            raise

    # 필요에 따라 기본적인 CRUD 메서드를 여기에 정의할 수 있습니다.