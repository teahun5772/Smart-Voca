# 2025-10-20 - 스마트 단어장 - 단어 추가/수정 다이얼로그
# 파일 위치: views/add_edit_word_dialog.py

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, 
    QLineEdit, QTextEdit, QCheckBox, 
    QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt
from utils.logger import logger

class AddEditWordDialog(QDialog):
    """
    단어 추가 및 수정을 위한 모달 다이얼로그.
    """
    def __init__(self, parent=None, word_data=None):
        super().__init__(parent)
        
        self.word_data = word_data # 수정 시 기존 데이터
        self.is_edit_mode = word_data is not None
        
        self.setWindowTitle("단어 수정" if self.is_edit_mode else "새 단어 추가")
        self.setModal(True)
        self.setGeometry(100, 100, 400, 300)
        
        self._setup_ui()
        self._load_data()
        
    def _setup_ui(self):
        """다이얼로그 UI 레이아웃 설정"""
        main_layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        # 1. 영단어 입력 필드
        self.english_input = QLineEdit()
        form_layout.addRow("영단어 (*)", self.english_input)
        
        # 2. 한국어 의미 입력 필드
        self.korean_input = QLineEdit()
        form_layout.addRow("한국어 의미 (*)", self.korean_input)
        
        # 3. 메모 입력 필드
        self.memo_input = QTextEdit()
        self.memo_input.setFixedHeight(80)
        form_layout.addRow("메모", self.memo_input)
        
        # 4. 즐겨찾기 체크박스
        self.favorite_checkbox = QCheckBox("즐겨찾기")
        form_layout.addRow("", self.favorite_checkbox)
        
        main_layout.addLayout(form_layout)
        
        # 5. 저장/취소 버튼
        self.save_button = QPushButton("저장")
        self.cancel_button = QPushButton("취소")
        
        main_layout.addWidget(self.save_button)
        main_layout.addWidget(self.cancel_button)
        
        # 시그널 연결
        self.save_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        
    def _load_data(self):
        """수정 모드일 경우 기존 데이터를 로드"""
        if self.is_edit_mode and self.word_data:
            self.english_input.setText(self.word_data.get('english', ''))
            self.korean_input.setText(self.word_data.get('korean', ''))
            self.memo_input.setText(self.word_data.get('memo', ''))
            is_fav = self.word_data.get('is_favorite', 0) == 1
            self.favorite_checkbox.setChecked(is_fav)

    def get_word_data(self) -> Dict[str, Any]:
        """입력된 데이터를 딕셔너리 형태로 반환"""
        data = {
            'english': self.english_input.text().strip(),
            'korean': self.korean_input.text().strip(),
            'memo': self.memo_input.toPlainText().strip(),
            'is_favorite': 1 if self.favorite_checkbox.isChecked() else 0
        }
        if self.is_edit_mode and self.word_data:
            data['word_id'] = self.word_data['word_id']
            
        return data