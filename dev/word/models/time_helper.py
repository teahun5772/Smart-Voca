# 2025-10-20 - 스마트 단어장 - 시간 관련 유틸리티
# 파일 위치: utils/time_helper.py

from datetime import datetime

def get_current_db_datetime() -> str:
    """
    현재 시간을 SQLite DB에 저장하기 위한 ISO 8601 형식(TEXT)으로 반환합니다.
    예: '2025-10-20 10:30:00'
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def format_datetime_for_display(db_datetime: str, fmt: str = "%Y.%m.%d %H:%M") -> str:
    """
    DB에서 읽어온 시간 문자열을 사용자 친화적인 형식으로 변환합니다.
    """
    try:
        dt_obj = datetime.strptime(db_datetime, "%Y-%m-%d %H:%M:%S")
        return dt_obj.strftime(fmt)
    except Exception:
        return "N/A"