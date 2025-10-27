# 2025-10-20 - 스마트 단어장 - 단어 관리 탭 View
# 파일 위치: views/word_manager_view.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, 
    QTableWidget, QTableWidgetItem, QHeaderView, 
    QPushButton, QLineEdit, QCheckBox, 
    QMessageBox, QAbstractItemView
)
from PyQt5.QtCore import Qt, pyqtSignal
from controllers.word_controller import WordController
from views.add_edit_word_dialog import AddEditWordDialog
from utils.logger import logger
from typing import List, Dict, Any

class WordManagerView(QWidget):
    """
    메인 윈도우의 '단어 관리' 탭을 구성하는 위젯입니다.
    """
    
    # 단어 목록이 변경되었음을 알리는 시그널 (예: 통계 탭 업데이트 등에 사용)
    word_list_updated = pyqtSignal() 

    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = WordController()
        self.word_list: List[Dict[str, Any]] = []
        self._setup_ui()
        self._connect_signals()
        self.load_words()

    def _setup_ui(self):
        """단어 관리 탭의 레이아웃과 위젯을 설정"""
        main_layout = QVBoxLayout(self)

        # 1. 검색 및 필터 영역
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("단어, 의미, 메모 검색...")
        self.favorite_only_check = QCheckBox("즐겨찾기만 보기")
        
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.favorite_only_check)
        
        main_layout.addLayout(search_layout)

        # 2. 단어 목록 테이블
        self.word_table = QTableWidget()
        self.word_table.setColumnCount(6)
        self.word_table.setHorizontalHeaderLabels([
            "ID", "영단어", "한국어 의미", "메모", "즐겨찾기", "숙련도"
        ])
        # ID와 메모 컬럼 숨기기 (필요 시 주석 해제)
        # self.word_table.setColumnHidden(0, True) # ID
        
        # 셀 전체 선택 허용 및 수정 불가 설정
        self.word_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.word_table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        # 컬럼 너비 조정
        header = self.word_table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch) # 영단어 컬럼을 가장 넓게
        header.setSectionResizeMode(2, QHeaderView.Stretch) # 한국어 컬럼을 넓게
        
        main_layout.addWidget(self.word_table)

        # 3. 관리 버튼 영역
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("단어 추가")
        self.edit_button = QPushButton("단어 수정")
        self.delete_button = QPushButton("단어 삭제")
        
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        
        main_layout.addLayout(button_layout)
        
    def _connect_signals(self):
        """위젯 이벤트와 메서드를 연결"""
        self.add_button.clicked.connect(self.add_word)
        self.edit_button.clicked.connect(self.edit_word)
        self.delete_button.clicked.connect(self.delete_selected_word)
        self.search_input.textChanged.connect(self.filter_words)
        self.favorite_only_check.stateChanged.connect(self.filter_words)

    def load_words(self):
        """단어 목록을 로드하고 테이블을 채웁니다."""
        self.word_list = self.controller.get_filtered_words(
            self.search_input.text(), 
            self.favorite_only_check.isChecked()
        )
        self._populate_table(self.word_list)
        self.word_list_updated.emit() # 외부(예: 통계 탭)에 업데이트 알림

    def filter_words(self):
        """검색 조건에 따라 단어 목록을 필터링하고 테이블을 새로 고칩니다."""
        self.load_words()

    def _populate_table(self, words: List[Dict[str, Any]]):
        """테이블 위젯에 단어 데이터를 표시"""
        self.word_table.setRowCount(len(words))
        
        for row_idx, word in enumerate(words):
            # ID (0)
            item_id = QTableWidgetItem(str(word.get('word_id', '')))
            item_id.setTextAlignment(Qt.AlignCenter)
            self.word_table.setItem(row_idx, 0, item_id)
            
            # 영단어 (1)
            self.word_table.setItem(row_idx, 1, QTableWidgetItem(word.get('english', '')))
            
            # 한국어 의미 (2)
            self.word_table.setItem(row_idx, 2, QTableWidgetItem(word.get('korean', '')))
            
            # 메모 (3)
            self.word_table.setItem(row_idx, 3, QTableWidgetItem(word.get('memo', '')))
            
            # 즐겨찾기 (4) - 아이콘 대신 텍스트로 임시 표시
            fav_text = "⭐" if word.get('is_favorite', 0) == 1 else ""
            item_fav = QTableWidgetItem(fav_text)
            item_fav.setTextAlignment(Qt.AlignCenter)
            self.word_table.setItem(row_idx, 4, item_fav)

            # 숙련도 (5) - 텍스트로 표시
            mastery_text = f"Level {word.get('mastery_level', 0)}"
            item_mastery = QTableWidgetItem(mastery_text)
            item_mastery.setTextAlignment(Qt.AlignCenter)
            self.word_table.setItem(row_idx, 5, item_mastery)
            
        self.word_table.resizeColumnsToContents()

    def add_word(self):
        """단어 추가 다이얼로그를 열고 처리"""
        dialog = AddEditWordDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_word_data()
            success, message = self.controller.add_word(
                english=data['english'], 
                korean=data['korean'], 
                memo=data['memo']
            )
            
            if success:
                QMessageBox.information(self, "성공", message)
                self.load_words()
            else:
                QMessageBox.warning(self, "오류", message)

    def edit_word(self):
        """선택된 단어의 수정 다이얼로그를 열고 처리"""
        selected_rows = self.word_table.selectedIndexes()
        if not selected_rows:
            QMessageBox.warning(self, "경고", "수정할 단어를 선택해 주세요.")
            return

        # 선택된 행의 ID (첫 번째 컬럼)를 가져옴
        selected_row_index = selected_rows[0].row()
        word_id_item = self.word_table.item(selected_row_index, 0)
        
        if not word_id_item:
             QMessageBox.critical(self, "오류", "선택된 단어의 ID를 찾을 수 없습니다.")
             return
             
        word_id = int(word_id_item.text())
        
        # 현재 로드된 리스트에서 해당 ID의 단어 데이터를 찾음
        word_data = next((w for w in self.word_list if w.get('word_id') == word_id), None)
        
        if not word_data:
            QMessageBox.critical(self, "오류", "선택된 단어 데이터를 메모리에서 찾을 수 없습니다.")
            return

        dialog = AddEditWordDialog(self, word_data=word_data)
        if dialog.exec_() == QDialog.Accepted:
            new_data = dialog.get_word_data()
            success, message = self.controller.update_word(
                word_id=new_data['word_id'],
                english=new_data['english'],
                korean=new_data['korean'],
                memo=new_data['memo'],
                is_favorite=new_data['is_favorite']
            )
            
            if success:
                QMessageBox.information(self, "성공", message)
                self.load_words()
            else:
                QMessageBox.warning(self, "오류", message)

    def delete_selected_word(self):
        """선택된 단어를 삭제합니다."""
        selected_rows = self.word_table.selectedIndexes()
        if not selected_rows:
            QMessageBox.warning(self, "경고", "삭제할 단어를 선택해 주세요.")
            return

        # 선택된 행의 ID를 가져옴
        selected_row_index = selected_rows[0].row()
        word_id_item = self.word_table.item(selected_row_index, 0)
        word_id = int(word_id_item.text())
        english_item = self.word_table.item(selected_row_index, 1)
        english = english_item.text()
        
        reply = QMessageBox.question(
            self, 
            "단어 삭제 확인", 
            f"단어 '{english}'(을)를 정말 삭제하시겠습니까? 관련 학습 기록도 삭제될 수 있습니다.",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            success, message = self.controller.delete_word(word_id)
            if success:
                QMessageBox.information(self, "성공", message)
                self.load_words()
            else:
                QMessageBox.critical(self, "오류", message)