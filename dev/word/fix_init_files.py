# 2025-10-20 - 스마트 단어장 - __init__.py 파일 일괄 수정
# 파일 위치: fix_init_files.py

import os

# 수정할 __init__.py 파일 경로 목록
init_files = [
    'database/__init__.py',
    'utils/__init__.py',
    'views/__init__.py',
    'views/word_management/__init__.py',
    'views/flashcard/__init__.py',
    'views/exam/__init__.py',
    'views/statistics/__init__.py',
    'views/settings/__init__.py',
    'models/__init__.py',
    'controllers/__init__.py',
]

# 작성할 내용 (빈 파일)
content = """# 2025-10-20 - 스마트 단어장 - 패키지 초기화
# 빈 파일로 유지
"""

# 각 파일 수정
fixed_count = 0
skipped_count = 0

for file_path in init_files:
    if os.path.exists(file_path):
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✓ 수정: {file_path}")
            fixed_count += 1
        except Exception as e:
            print(f"✗ 오류: {file_path} - {e}")
    else:
        print(f"- 건너뜀: {file_path} (파일 없음)")
        skipped_count += 1

print(f"\n완료! 수정: {fixed_count}개, 건너뜀: {skipped_count}개")