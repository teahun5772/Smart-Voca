# 2025-10-28 - 스마트 단어장 - 데이터베이스 연결 관리
# 파일 위치: database/db_connection.py
# 목적: SQLite 데이터베이스 연결 관리 및 초기화 (Singleton 패턴)

import sqlite3
import os
import logging
from utils.logger import get_logger

# 클래스 외부에서 로거 인스턴스 획득
logger = get_logger()

class DBConnection:
    """
    Singleton 패턴으로 데이터베이스 연결 관리
    """
    _instance = None
    _connection = None
    _config = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DBConnection, cls).__new__(cls)
        return cls._instance
        
    def _get_logger(self):
        """안전하게 logger 가져오기"""
        return logging.getLogger('SmartVocabBuilder')
            
    def initialize(self, config):
        """
        데이터베이스 초기화 (연결 설정 및 테이블 생성)
        
        Args:
            config: config 모듈
        """
        
        if self._connection is not None:
            logger.info("데이터베이스 연결이 이미 초기화되어 있습니다.")
            return
            
        self._config = config
        
        # 데이터베이스 파일 경로 설정
        db_path = os.path.join(self._config.DB_DIR, self._config.DB_NAME)
        
        # 디렉토리가 없으면 생성
        if not os.path.exists(self._config.DB_DIR):
            os.makedirs(self._config.DB_DIR)
            logger.info(f"데이터베이스 디렉토리 생성: {self._config.DB_DIR}")

        try:
            self._connection = sqlite3.connect(db_path)
            self._connection.execute("PRAGMA foreign_keys = ON") # 외래 키 활성화
            logger.info(f"데이터베이스 연결 성공: {db_path}")
            
            self.create_tables()
            
        except sqlite3.Error as e:
            logger.critical(f"데이터베이스 연결 실패: {e}", exc_info=True)
            
    def get_connection(self) -> sqlite3.Connection:
        """연결된 데이터베이스 객체를 반환"""
        if self._connection is None:
            raise Exception("데이터베이스 연결이 초기화되지 않았습니다. initialize()를 먼저 호출하세요.")
        return self._connection
        
    def create_tables(self):
        """필요한 테이블들을 생성합니다. (기존 테이블이 있다면 IF NOT EXISTS로 건너뜀)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 1. words 테이블 (단어 관리의 핵심 테이블) - WordModel이 사용하는 최신 스키마
        # 이 테이블은 DB 파일이 새로 생성될 때 이 스키마로 만들어집니다.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS words (
                word_id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL, 
                meaning TEXT NOT NULL, 
                category TEXT,
                memo TEXT,
                is_favorite INTEGER NOT NULL DEFAULT 0,
                is_deleted INTEGER NOT NULL DEFAULT 0,
                created_date TEXT NOT NULL,
                modified_date TEXT NOT NULL
            )
        """)
        
        # 2. user_settings 테이블
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT,
                setting_type TEXT,
                description TEXT,
                modified_date TEXT NOT NULL
            )
        """)
        
        conn.commit()
        logger.info("데이터베이스 테이블 생성/확인 완료")
        
# Singleton 인스턴스를 쉽게 접근할 수 있도록 정의
db_connection = DBConnection()


# --- 스키마 업그레이드 함수 (main.py에서 호출 예정) ---
def ensure_word_table_schema(conn):
    """
    words 테이블의 스키마를 확인하고, WordModel에서 사용하는 필수 컬럼이
    누락되었을 경우 ALTER TABLE 명령을 통해 추가합니다.
    """
    cursor = conn.cursor()
    
    required_columns = {
        'word': "word TEXT NOT NULL DEFAULT ''",
        'meaning': "meaning TEXT NOT NULL DEFAULT ''",
        'category': "category TEXT",
        'memo': "memo TEXT",
        'is_favorite': "is_favorite INTEGER NOT NULL DEFAULT 0",
        'is_deleted': "is_deleted INTEGER NOT NULL DEFAULT 0",
    }
    
    # 현재 words 테이블의 컬럼 정보 조회
    try:
        cursor.execute("PRAGMA table_info(words)")
        current_columns = {info[1] for info in cursor.fetchall()}
    except sqlite3.OperationalError:
        logger.warning("words 테이블이 존재하지 않아 스키마 업그레이드를 건너뜁니다.")
        return
        
    # 누락된 컬럼 추가
    for col_name, col_definition in required_columns.items():
        if col_name not in current_columns:
            try:
                # ALTER TABLE 명령을 통해 누락된 컬럼 추가
                cursor.execute(f"ALTER TABLE words ADD COLUMN {col_definition}")
                logger.info(f"words 테이블 스키마 업그레이드: '{col_name}' 컬럼 추가됨.")
            except Exception as e:
                logger.critical(f"words 테이블 ALTER 실패 (컬럼: {col_name}): {e}", exc_info=True)

    conn.commit()
# --- 스키마 업그레이드 함수 끝 ---
