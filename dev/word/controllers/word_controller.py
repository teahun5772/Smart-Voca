# 2025-10-27 - 스마트 단어장 - 단어 관리 컨트롤러
# 파일 위치: controllers/word_controller.py
# 목적: 단어 관리 View와 Model 사이의 비즈니스 로직 처리

from models.word_model import WordModel
from utils.logger import get_logger
import csv
import os

logger = get_logger()

class WordController:
    """
    단어 관리 기능의 비즈니스 로직을 담당합니다.
    데이터 조회, 검색, CRUD 요청을 모델로 전달하고 결과를 처리합니다.
    """

    def __init__(self):
        self.model = WordModel()
        logger.info("WordController 초기화 완료")

    # F4: 단어 목록 조회 및 검색
    def load_words(self, search_term: str = None, category: str = None, is_favorite: bool = None) -> list:
        """
        검색 조건에 맞는 단어 목록을 Model에서 가져와 반환합니다.
        
        반환 형식: [(word_id, word, meaning, category, memo, is_favorite, created_date), ...]
        """
        is_favorite_int = 1 if is_favorite is True else (0 if is_favorite is False else None)
        
        words = self.model.get_words(search_term, category, is_favorite_int)
        logger.debug(f"단어 목록 로드 완료. 검색어: {search_term}, 카테고리: {category}, 즐겨찾기: {is_favorite}. 결과 {len(words)}개")
        return words

    # F5: 단어 추가/수정/삭제
    def add_word(self, word: str, meaning: str, category: str, memo: str = None) -> bool:
        """새 단어를 추가합니다."""
        if not word or not meaning:
            logger.warning("단어 추가 실패: 단어 또는 의미가 누락되었습니다.")
            return False
        return self.model.add_word(word.strip(), meaning.strip(), category.strip(), memo.strip() if memo else None) is not None

    def update_word(self, word_id: int, word: str, meaning: str, category: str, memo: str, is_favorite: bool) -> bool:
        """기존 단어를 수정합니다."""
        if not word or not meaning:
            logger.warning("단어 수정 실패: 단어 또는 의미가 누락되었습니다.")
            return False
        is_favorite_int = 1 if is_favorite else 0
        return self.model.update_word(word_id, word.strip(), meaning.strip(), category.strip(), memo.strip() if memo else None, is_favorite_int)

    def delete_word(self, word_id: int) -> bool:
        """단어를 논리적으로 삭제합니다."""
        return self.model.delete_word(word_id)

    # 카테고리 목록 조회
    def load_categories(self) -> list:
        """등록된 모든 카테고리 목록을 반환합니다."""
        return self.model.get_all_categories()
    
    # F6: CSV 임포트
    def import_words_from_csv(self, file_path: str) -> dict:
        """CSV 파일에서 단어를 읽어 데이터베이스에 저장합니다."""
        if not os.path.exists(file_path):
            logger.error(f"CSV 임포트 실패: 파일을 찾을 수 없음 ({file_path})")
            return {"success": 0, "fail": 0, "total": 0}

        success_count = 0
        fail_count = 0
        total_count = 0

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # 헤더(Header) 건너뛰기
                
                for row in reader:
                    total_count += 1
                    try:
                        # CSV 파일 구조: word, meaning, category, memo (총 4개 필드 가정)
                        word = row[0].strip()
                        meaning = row[1].strip()
                        category = row[2].strip() if len(row) > 2 else '기본'
                        memo = row[3].strip() if len(row) > 3 else None
                        
                        if self.model.add_word(word, meaning, category, memo):
                            success_count += 1
                        else:
                            fail_count += 1
                    except IndexError as e:
                        logger.warning(f"CSV 임포트 중 행 처리 실패 (컬럼 부족): {row}")
                        fail_count += 1
                    except Exception as e:
                        logger.error(f"CSV 임포트 중 예외 발생: {e}, row: {row}", exc_info=True)
                        fail_count += 1
                        
        except Exception as e:
            logger.critical(f"CSV 파일 처리 중 치명적인 오류 발생: {e}", exc_info=True)
            return {"success": 0, "fail": 0, "total": 0}

        logger.info(f"CSV 임포트 완료. 성공: {success_count}, 실패: {fail_count}, 전체: {total_count}")
        return {"success": success_count, "fail": fail_count, "total": total_count}

    # F6: CSV 엑스포트
    def export_words_to_csv(self, file_path: str, words_data: list) -> bool:
        """단어 목록을 CSV 파일로 내보냅니다."""
        
        # 파일 경로가 없으면 임포트 오류 방지
        dir_name = os.path.dirname(file_path)
        if dir_name and not os.path.exists(dir_name):
             os.makedirs(dir_name)

        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # 헤더 작성
                writer.writerow(['단어', '의미', '카테고리', '메모', '즐겨찾기', '등록일'])
                
                # 데이터 작성 (모델 반환 형식에 맞춤)
                for word_id, word, meaning, category, memo, is_favorite, created_date in words_data:
                    is_favorite_str = 'Y' if is_favorite == 1 else 'N'
                    writer.writerow([word, meaning, category, memo if memo else '', is_favorite_str, created_date])
            
            logger.info(f"단어 목록 CSV 엑스포트 성공: {file_path}, {len(words_data)}개")
            return True
        except Exception as e:
            logger.error(f"단어 목록 CSV 엑스포트 실패: {e}", exc_info=True)
            return False

