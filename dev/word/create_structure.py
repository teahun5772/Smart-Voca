# 2025-10-20 - 스마트 단어장 - 프로젝트 구조 생성 스크립트
# 파일 위치: create_structure.py

import os

# 생성할 디렉토리 목록
directories = [
    'database',
    'models',
    'controllers',
    'views',
    'views/word_management',
    'views/flashcard',
    'views/exam',
    'views/statistics',
    'views/settings',
    'utils',
    'resources',
    'resources/icons',
    'resources/styles',
    'logs',
    'tests'
]

# 디렉토리 생성
for directory in directories:
    os.makedirs(directory, exist_ok=True)
    print(f"✓ 생성: {directory}/")
    
    # __init__.py 파일 생성 (resources, logs, tests 제외)
    if directory not in ['resources', 'logs', 'tests', 'resources/icons', 'resources/styles']:
        init_file = os.path.join(directory, '__init__.py')
        if not os.path.exists(init_file):
            with open(init_file, 'w', encoding='utf-8') as f:
                f.write('')
            print(f"  → {init_file} 생성")

print("\n✅ 프로젝트 구조 생성 완료!")