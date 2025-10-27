# 2025-10-20 - 스마트 단어장 - 날짜/시간 헬퍼
# 파일 위치: utils/datetime_helper.py

from datetime import datetime

def get_current_db_datetime():
    """
    현재 시간을 DB 저장용 ISO 8601 형식으로 반환
    
    Returns:
        str: ISO 8601 형식 날짜시간 문자열 (예: 2025-10-20T00:55:30)
    """
    return datetime.now().strftime('%Y-%m-%dT%H:%M:%S')

def format_datetime_for_display(datetime_str):
    """
    DB에 저장된 날짜시간 문자열을 화면 표시용으로 변환
    
    Args:
        datetime_str: ISO 8601 형식 날짜시간 문자열
    
    Returns:
        str: 화면 표시용 날짜시간 (예: 2025-10-20 00:55)
    """
    if not datetime_str:
        return ""
    
    try:
        dt = datetime.fromisoformat(datetime_str)
        return dt.strftime('%Y-%m-%d %H:%M')
    except:
        return datetime_str

def get_date_only(datetime_str):
    """
    날짜시간 문자열에서 날짜만 추출
    
    Args:
        datetime_str: ISO 8601 형식 날짜시간 문자열
    
    Returns:
        str: 날짜만 (예: 2025-10-20)
    """
    if not datetime_str:
        return ""
    
    try:
        dt = datetime.fromisoformat(datetime_str)
        return dt.strftime('%Y-%m-%d')
    except:
        return datetime_str