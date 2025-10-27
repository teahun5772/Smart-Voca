# 2025-10-27 - 스마트 단어장 - 단어 관리 모델
# 파일 위치: models/word_model.py
# 목적: words 테이블에 대한 CRUD 작업 수행

import sqlite3
from database.db_connection import db_connection
from utils.logger import get_logger
from datetime import datetime

logger = get_logger()

class WordModel:
    """
    단어(words) 테이블의 데이터 액세스를 담당하는 모델 클래스입니다.
    """

    def __init__(self):
        self.conn = db_connection.get_connection()

    # F5: 단어 추가
    def add_word(self, word: str, meaning: str, category: str, memo: str = None):
        """새 단어를 데이터베이스에 추가합니다."""
        sql = """
            INSERT INTO words 
            (word, meaning, category, memo, created_date, modified_date, is_deleted, is_favorite)
            VALUES (?, ?, ?, ?, ?, ?, 0, 0)
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, (word, meaning, category, memo, now, now))
            self.conn.commit()
            logger.info(f"단어 추가 성공: {word}")
            return cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"단어 추가 중 DB 오류 발생 ({word}): {e}", exc_info=True)
            return None

    # F5: 단어 수정
    def update_word(self, word_id: int, word: str, meaning: str, category: str, memo: str, is_favorite: int):
        """기존 단어의 정보를 수정합니다."""
        sql = """
            UPDATE words SET 
            word = ?, meaning = ?, category = ?, memo = ?, modified_date = ?, is_favorite = ?
            WHERE word_id = ? AND is_deleted = 0
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, (word, meaning, category, memo, now, is_favorite, word_id))
            self.conn.commit()
            logger.info(f"단어 수정 성공: ID {word_id}")
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"단어 수정 중 DB 오류 발생 (ID {word_id}): {e}", exc_info=True)
            return False

    # F5: 단어 삭제 (논리적 삭제)
    def delete_word(self, word_id: int):
        """단어를 논리적으로 삭제합니다 (is_deleted = 1)."""
        sql = """
            UPDATE words SET is_deleted = 1, modified_date = ?
            WHERE word_id = ?
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, (now, word_id))
            self.conn.commit()
            logger.info(f"단어 삭제 성공: ID {word_id}")
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"단어 삭제 중 DB 오류 발생 (ID {word_id}): {e}", exc_info=True)
            return False

    # F4: 단어 목록 조회/검색
    def get_words(self, search_term: str = None, category: str = None, is_favorite: int = None):
        """검색 조건에 맞는 단어 목록을 반환합니다."""
        base_sql = """
            SELECT word_id, word, meaning, category, memo, is_favorite, created_date
            FROM words
            WHERE is_deleted = 0
        """
        params = []
        conditions = []

        if search_term:
            # F4: 단어/의미/메모 기준 검색 지원
            conditions.append("(word LIKE ? OR meaning LIKE ? OR memo LIKE ?)")
            # LIKE 검색을 위해 '%' 추가
            like_term = f'%{search_term}%'
            params.extend([like_term, like_term, like_term])

        if category and category != "전체":
            conditions.append("category = ?")
            params.append(category)

        if is_favorite is not None:
            conditions.append("is_favorite = ?")
            params.append(is_favorite)

        if conditions:
            base_sql += " AND " + " AND ".join(conditions)

        base_sql += " ORDER BY word COLLATE NOCASE ASC"
        
        try:
            cursor = self.conn.cursor()
            cursor.execute(base_sql, params)
            # 결과는 튜플 리스트로 반환됩니다.
            # (word_id, word, meaning, category, memo, is_favorite, created_date)
            return cursor.fetchall() 
        except sqlite3.Error as e:
            logger.error(f"단어 목록 조회 중 DB 오류 발생: {e}", exc_info=True)
            return []

    # 단어 관리 기능에 필요한 전체 카테고리 목록 조회
    def get_all_categories(self):
        """등록된 모든 카테고리 목록을 중복 없이 반환합니다."""
        sql = "SELECT DISTINCT category FROM words WHERE is_deleted = 0 AND category IS NOT NULL ORDER BY category ASC"
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql)
            # (category,) 형태의 튜플 리스트에서 카테고리 이름만 추출
            categories = [row[0] for row in cursor.fetchall() if row[0]]
            # '전체' 옵션을 포함하여 반환
            return ['전체'] + categories
        except sqlite3.Error as e:
            logger.error(f"카테고리 목록 조회 중 DB 오류 발생: {e}", exc_info=True)
            return ['전체']
