# 2025-10-20 - 스마트 단어장 - 학습 데이터 모델
# 파일 위치: models/learning_model.py

import sqlite3
from typing import Optional, List, Dict
from models.base_model import BaseModel
# 절대 경로 임포트 강제: utils.logger 대신 logger, get_current_db_datetime를 사용
from utils.logger import logger
from utils.time_helper import get_current_db_datetime 
# ... (LearningModel 클래스 내부 코드는 이전과 동일)

class LearningModel(BaseModel):
    def __init__(self):
        super().__init__('learning_session')

    # --- 학습 세션 관리 ---

    def start_session(self, session_type: str, study_mode: str) -> Optional[int]:
        """
        새로운 학습 세션을 시작하고 session_id를 반환합니다.
        """
        sql = """
            INSERT INTO learning_session (session_type, study_mode, start_time, total_words, correct_count, incorrect_count)
            VALUES (?, ?, ?, 0, 0, 0)
        """
        start_time = get_current_db_datetime() 
        params = (session_type, study_mode, start_time)
        
        try:
            self._cursor.execute(sql, params)
            self._conn.commit()
            return self._cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"세션 시작 실패: {e}", exc_info=True)
            return None

    def end_session(self, session_id: int, total_words: int, correct_count: int, incorrect_count: int) -> bool:
        """
        학습 세션을 종료하고 결과 및 종료 시간을 업데이트합니다.
        """
        sql = """
            UPDATE learning_session 
            SET end_time = ?, total_words = ?, correct_count = ?, incorrect_count = ?
            WHERE session_id = ?
        """
        end_time = get_current_db_datetime()
        params = (end_time, total_words, correct_count, incorrect_count, session_id)
        
        try:
            self._cursor.execute(sql, params)
            self._conn.commit()
            return self._cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"세션 ID {session_id} 종료 실패: {e}", exc_info=True)
            return False

    # --- 학습 이력 및 숙련도 관리 ---

    def record_learning_history(self, session_id: int, word_id: int, is_correct: bool) -> bool:
        """
        단어별 학습 이력을 기록하고, Word 테이블의 mastery_level, wrong_note를 업데이트합니다.
        """
        try:
            # 0. 공통 변수 설정
            record_time = get_current_db_datetime() 
            is_correct_int = 1 if is_correct else 0
            
            # 1. learning_history 기록
            sql_history = """
                INSERT INTO learning_history (session_id, word_id, is_correct, record_time)
                VALUES (?, ?, ?, ?)
            """
            params_history = (session_id, word_id, is_correct_int, record_time)
            self._cursor.execute(sql_history, params_history)
            
            # 2. word 테이블의 mastery_level 업데이트 
            
            # 현재 레벨 조회
            self._cursor.execute("SELECT mastery_level FROM word WHERE word_id = ?", (word_id,))
            current_level = self._cursor.fetchone()[0] if self._cursor.rowcount > 0 else 0
            
            new_level = current_level + (1 if is_correct else -1)
            new_level = max(0, min(5, new_level)) # 0~5 범위 제한

            sql_mastery = "UPDATE word SET mastery_level = ?, modified_date = ? WHERE word_id = ?"
            self._cursor.execute(sql_mastery, (new_level, record_time, word_id))


            # 3. 오답 노트 업데이트 로직 (오답 시에만)
            if not is_correct:
                sql_wrong_note = """
                    INSERT INTO wrong_note (word_id, last_incorrect_date, total_incorrect_count)
                    VALUES (?, ?, 1)
                    ON CONFLICT(word_id) DO UPDATE SET 
                        last_incorrect_date = excluded.last_incorrect_date,
                        total_incorrect_count = total_incorrect_count + 1
                """
                params_wrong_note = (word_id, record_time)
                self._cursor.execute(sql_wrong_note, params_wrong_note)

            self._conn.commit()
            return True
        
        except sqlite3.Error as e:
            logger.error(f"학습 이력 기록 실패 (Word ID: {word_id}): {e}", exc_info=True)
            self._conn.rollback()
            return False
            
    def get_words_for_learning(self, mode: str, word_count: int, is_favorite_only: bool = False) -> List[Dict]:
        """
        학습 모드에 따라 단어 목록을 조회합니다. (FlashcardController에서 사용)
        """
        base_query = """
            SELECT w.word_id, w.english, w.korean, w.memo, w.is_favorite, w.mastery_level 
            FROM word w
        """
        condition = " WHERE 1=1 "
        order_by = ""
        
        params = []
        
        if is_favorite_only:
            condition += " AND w.is_favorite = 1 "

        if mode == 'random':
            # SQLite의 RANDOM() 함수를 사용하여 무작위 정렬
            order_by = " ORDER BY RANDOM() "
        elif mode == 'low_mastery':
            # 숙련도 낮은 단어 우선 정렬
            order_by = " ORDER BY w.mastery_level ASC, w.modified_date ASC "
        elif mode == 'wrong_note':
            # 오답 노트에 있는 단어 우선 정렬 (JOIN 필요)
            base_query += " INNER JOIN wrong_note wn ON w.word_id = wn.word_id "
            order_by = " ORDER BY wn.total_incorrect_count DESC, wn.last_incorrect_date ASC "
        elif mode == 'sequential':
            order_by = " ORDER BY w.word_id ASC "
            
        limit = f" LIMIT {word_count} " if word_count > 0 else ""
        
        query = base_query + condition + order_by + limit
        
        try:
            self._cursor.execute(query, params)
            rows = self._cursor.fetchall()
            
            column_names = [desc[0] for desc in self._cursor.description]
            words = [dict(zip(column_names, row)) for row in rows]
            return words
            
        except sqlite3.Error as e:
            logger.error(f"학습 단어 조회 실패 (Mode: {mode}): {e}", exc_info=True)
            return []