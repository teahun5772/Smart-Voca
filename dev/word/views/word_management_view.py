# 2025-10-27 - 스마트 단어장 - 단어 관리 뷰
# 파일 위치: views/word_management_view.py
# 목적: 단어 목록 조회 및 관리 UI 제공 (F4, F5, F6)


from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QLineEdit, QPushButton, QTableView, QHeaderView, QTableWidgetItem, # <--- QTableWidgetItem 추가
    QFileDialog, QMessageBox, QDialog, QAbstractItemView, QFormLayout, # <--- QFormLayout 추가
    QComboBox, QCheckBox, QLabel 
)
from PyQt5.QtCore import Qt, QModelIndex, QDateTime, QSortFilterProxyModel
from controllers.word_controller import WordController
from models.word_table_model import WordTableModel
from utils.logger import get_logger

logger = get_logger()

# WordTableModel에 필요한 컬럼 정의는 WordTableModel 내부로 이동하는 것이 일반적이나,
# 뷰에서 ID 인덱스가 필요하므로 유지합니다.
class WordManagementView(QWidget):
    """
    단어 목록 표시, 검색, 추가, 수정, 삭제 기능을 제공하는 탭 위젯입니다.
    """
    
    # 테이블 컬럼 정의 (WordModel.get_words 반환 순서와 일치해야 함)
    COLUMN_HEADERS = ["ID", "단어", "의미", "카테고리", "메모", "즐겨찾기", "등록일"]
    COLUMN_COUNT = len(COLUMN_HEADERS)
    # word_id 컬럼 인덱스
    ID_COLUMN_INDEX = 0

    def __init__(self):
        super().__init__()
        self.controller = WordController()
        # 🚨 수정 1: WordTableModel 인스턴스 초기화 및 데이터 로드를 Model로 이관
        self.table_model = WordTableModel(self.COLUMN_HEADERS) 
        self.proxy_model = QSortFilterProxyModel(self)
        self.proxy_model.setSourceModel(self.table_model)
        
        self.init_ui()
        self.load_data() # 초기 데이터 로드

    def init_ui(self):
        """UI 컴포넌트 초기화 및 레이아웃 설정"""
        main_layout = QVBoxLayout(self)
        
        # 1. 검색 및 필터링 영역
        filter_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("단어, 의미, 메모 검색...")
        self.search_input.returnPressed.connect(self.load_data) # 엔터키로 검색
        self.search_btn = QPushButton("검색")
        self.search_btn.clicked.connect(self.load_data)
        
        self.category_combo = QComboBox()
        self.category_combo.currentIndexChanged.connect(self.load_data)

        self.favorite_check = QCheckBox("즐겨찾기만")
        self.favorite_check.stateChanged.connect(self.load_data)

        filter_layout.addWidget(QLabel("카테고리:"))
        filter_layout.addWidget(self.category_combo)
        filter_layout.addWidget(self.favorite_check)
        filter_layout.addWidget(self.search_input)
        filter_layout.addWidget(self.search_btn)
        filter_layout.addStretch(1)
        
        main_layout.addLayout(filter_layout)

        # 2. 단어 목록 테이블
        self.word_table = QTableView()
        # 🚨 수정 2: QTableView에 Proxy Model을 연결 (정렬/필터링 기능 사용)
        self.word_table.setModel(self.proxy_model) 

        # 테이블 속성 설정 (QAbstractItemView 상수는 유지)
        self.word_table.setEditTriggers(QAbstractItemView.NoEditTriggers) # 수정 불가 설정
        self.word_table.setSelectionBehavior(QAbstractItemView.SelectRows) # 행 단위 선택
        self.word_table.setSelectionMode(QAbstractItemView.SingleSelection) # 단일 행 선택
        # ID 컬럼 숨김 (Model/View 아키텍처에서는 Proxy Model이나 View에서 숨깁니다)
        self.word_table.setColumnHidden(self.ID_COLUMN_INDEX, True)
        self.word_table.setSortingEnabled(True) # 정렬 기능 활성화

        # 테이블 헤더 설정 (자동 크기 조절)
        header = self.word_table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch) # 단어 컬럼 너비 최대화
        header.setSectionResizeMode(2, QHeaderView.Stretch) # 의미 컬럼 너비 최대화
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents) # 카테고리
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents) # 즐겨찾기
        
        # 더블 클릭 시 단어 수정 다이얼로그 호출
        self.word_table.doubleClicked.connect(self.open_edit_dialog)
        
        main_layout.addWidget(self.word_table)
        
        # 3. 버튼 영역 (추가, 수정, 삭제, 임포트, 엑스포트)
        button_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("단어 추가")
        self.add_btn.clicked.connect(lambda: self.open_edit_dialog())

        self.edit_btn = QPushButton("단어 수정")
        self.edit_btn.clicked.connect(self.open_edit_dialog)

        self.delete_btn = QPushButton("단어 삭제")
        self.delete_btn.clicked.connect(self.delete_word)
        
        self.import_btn = QPushButton("CSV 가져오기(Import)")
        self.import_btn.clicked.connect(self.import_csv)
        
        self.export_btn = QPushButton("CSV 내보내기(Export)")
        self.export_btn.clicked.connect(self.export_csv)

        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addStretch(1) # 공간 확보
        button_layout.addWidget(self.import_btn)
        button_layout.addWidget(self.export_btn)
        
        main_layout.addLayout(button_layout)
        
        logger.info("WordManagementView UI 초기화 완료")

    # --- 데이터 로드 및 갱신 ---
    def load_data(self):
        """
        현재 검색/필터 조건에 맞는 데이터를 로드하고 테이블에 표시합니다.
        """
        logger.info("단어 관리 데이터 로드 시작")
        
        # 1. 카테고리 콤보 박스 갱신 (선택된 값 유지 시도)
        selected_category = self.category_combo.currentText()
        # 🚨 수정: update_category_combo의 인수가 self.controller.load_categories()의 반환값을 사용하도록 수정
        self.update_category_combo(self.controller.load_categories(), selected_category)
        
        # 2. 검색 조건 설정
        search_term = self.search_input.text().strip()
        current_category = self.category_combo.currentText()
        category_filter = current_category if current_category != "전체" else None
        is_favorite_filter = True if self.favorite_check.isChecked() else None
        
        # 3. 데이터 로드
        words = self.controller.load_words(
            search_term=search_term,
            category=category_filter,
            is_favorite=is_favorite_filter
        )
        
        # 4. 테이블에 표시 (🚨 수정 3: QTableWidget 로직을 QTableModel 로직으로 대체)
        # QTableView는 모델에 데이터를 전달하면 됩니다.
        self.table_model.set_data(words)

        # QSortFilterProxyModel에 필터 텀 설정
        if search_term:
            # 모든 컬럼을 검색하도록 -1 설정, 정규 표현식 사용
            self.proxy_model.setFilterKeyColumn(-1) 
            self.proxy_model.setFilterRegularExpression(search_term)
        else:
            self.proxy_model.setFilterRegularExpression("")
        
        # proxy model이 소스 모델을 통해 데이터를 가져오므로 setRowCount/setItem은 불필요
        # QTableView의 크기 조절은 헤더 설정으로 충분
        
        # setRowCount/setItem이 제거되면서 QTableWidgetItem 임포트 불필요해짐.
        # 그러나 WordEditDialog에서는 여전히 QFormLayout이 필요함. (상단 임포트에서 해결)
        
        self.word_table.resizeColumnsToContents()
        logger.info(f"단어 관리 테이블 갱신 완료. {len(words)}개 항목 표시.")

    # 🚨 수정: update_category_combo 함수 시그니처 수정
    def update_category_combo(self, categories: list, current_selection: str = None):
        """카테고리 콤보 박스를 데이터베이스의 최신 카테고리 목록으로 갱신합니다."""
        self.category_combo.blockSignals(True) # 시그널 일시 차단
        
        # 데이터베이스에서 가져온 카테고리 목록을 사용
        categories_with_all = ["전체"] + categories
        
        self.category_combo.clear()
        self.category_combo.addItems(categories_with_all)
        
        # 기존에 선택된 값이 있다면 그 값을 다시 선택
        if current_selection in categories_with_all:
            index = self.category_combo.findText(current_selection)
            self.category_combo.setCurrentIndex(index)
        
        self.category_combo.blockSignals(False) # 시그널 재개

    # --- CRUD 및 파일 입출력 이벤트 핸들러 ---
    
    def open_edit_dialog(self):
        """
        단어 추가 또는 수정 다이얼로그를 엽니다.
        """
        # 🚨 수정: Proxy Model을 사용하므로 선택된 행을 Source Model의 인덱스로 변환해야 합니다.
        selected_index = self.word_table.currentIndex()
        word_id = None
        initial_data = {}
        
        # 수정 모드인 경우
        if self.sender() == self.edit_btn or selected_index.isValid():
            if not selected_index.isValid():
                QMessageBox.warning(self, "경고", "수정할 단어를 목록에서 선택해주세요.")
                return

            # Proxy Index를 Source Index로 변환
            source_index = self.proxy_model.mapToSource(selected_index)
            
            # ID는 0번째 컬럼
            word_id_index = self.table_model.index(source_index.row(), self.ID_COLUMN_INDEX)
            word_id = self.table_model.data(word_id_index, Qt.DisplayRole)
            
            # 테이블 데이터 읽기 (모델에서 직접 데이터 읽기)
            # 단어(1), 의미(2), 카테고리(3), 메모(4), 즐겨찾기(5)
            initial_data = {
                "word": self.table_model.data(self.table_model.index(source_index.row(), 1), Qt.DisplayRole),
                "meaning": self.table_model.data(self.table_model.index(source_index.row(), 2), Qt.DisplayRole),
                "category": self.table_model.data(self.table_model.index(source_index.row(), 3), Qt.DisplayRole),
                "memo": self.table_model.data(self.table_model.index(source_index.row(), 4), Qt.DisplayRole),
                "is_favorite": self.table_model.data(self.table_model.index(source_index.row(), 5), Qt.DisplayRole) == "⭐"
            }
            
            title = "단어 수정"
        # 추가 모드인 경우
        else:
            title = "새 단어 추가"
        
        # WordEditDialog는 WordManagementView.load_data()가 호출한 컨트롤러를 사용해야 합니다.
        dialog = WordEditDialog(word_id=word_id, initial_data=initial_data, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_data() # 데이터 변경 후 테이블 갱신

    def delete_word(self):
        """선택된 단어를 삭제합니다."""
        # 🚨 수정: Proxy Model을 사용하므로 선택된 행을 Source Model의 인덱스로 변환해야 합니다.
        selected_index = self.word_table.currentIndex()
        if not selected_index.isValid():
            QMessageBox.warning(self, "경고", "삭제할 단어를 목록에서 선택해주세요.")
            return

        source_index = self.proxy_model.mapToSource(selected_index)
        
        # 모델에서 word_id와 단어 추출
        word_id_index = self.table_model.index(source_index.row(), self.ID_COLUMN_INDEX)
        word_index = self.table_model.index(source_index.row(), 1)
        
        word_id = self.table_model.data(word_id_index, Qt.DisplayRole)
        word = self.table_model.data(word_index, Qt.DisplayRole)
        
        if not word or not word_id:
            QMessageBox.critical(self, "오류", "선택된 단어의 정보가 유효하지 않습니다.")
            return

        word_id = int(word_id)
        
        reply = QMessageBox.question(self, '확인', 
            f"단어 '{word}'를 정말 삭제하시겠습니까? (삭제 후 복구 불가)",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            if self.controller.delete_word(word_id):
                QMessageBox.information(self, "성공", f"단어 '{word}'가 삭제되었습니다.")
                self.load_data() # 테이블 갱신
            else:
                QMessageBox.critical(self, "오류", f"단어 '{word}' 삭제에 실패했습니다.")

    def import_csv(self):
        """CSV 파일 가져오기 (Import)"""
        file_path, _ = QFileDialog.getOpenFileName(self, 
                                                   "단어 목록 CSV 가져오기", 
                                                   "", 
                                                   "CSV 파일 (*.csv)")
        if file_path:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            result = self.controller.import_words_from_csv(file_path)
            QApplication.restoreOverrideCursor()
            
            if result["total"] > 0:
                QMessageBox.information(self, "임포트 완료", 
                                        f"총 {result['total']}개 항목 중\n"
                                        f"성공: {result['success']}개\n"
                                        f"실패: {result['fail']}개")
                self.load_data() # 데이터 갱신
            else:
                QMessageBox.critical(self, "임포트 오류", "CSV 파일을 읽거나 처리하는 데 실패했습니다. 파일 형식(word, meaning, category, memo)을 확인해주세요.")

    def export_csv(self):
        """CSV 파일로 내보내기 (Export)"""
        file_path, _ = QFileDialog.getSaveFileName(self, 
                                                  "단어 목록 CSV 내보내기", 
                                                  "단어장_내보내기.csv", 
                                                  "CSV 파일 (*.csv)")
        if file_path:
            # 현재 필터링된 모든 단어 데이터를 가져옵니다.
            words_to_export = self.controller.load_words(
                search_term=self.search_input.text().strip(),
                category=self.category_combo.currentText() if self.category_combo.currentText() != "전체" else None,
                is_favorite=True if self.favorite_check.isChecked() else None
            )

            if not words_to_export:
                QMessageBox.warning(self, "경고", "내보낼 단어가 없습니다.")
                return

            QApplication.setOverrideCursor(Qt.WaitCursor)
            success = self.controller.export_words_to_csv(file_path, words_to_export)
            QApplication.restoreOverrideCursor()
            
            if success:
                QMessageBox.information(self, "엑스포트 성공", f"단어 {len(words_to_export)}개를\n{file_path}\n으로 내보냈습니다.")
            else:
                QMessageBox.critical(self, "엑스포트 오류", "파일 저장에 실패했습니다.")


# --- 단어 추가/수정 다이얼로그 (WordEditDialog) ---

class WordEditDialog(QDialog):
    """
    단어 추가 및 수정에 사용되는 모달 다이얼로그입니다.
    """
    def __init__(self, word_id: int = None, initial_data: dict = None, parent=None):
        super().__init__(parent)
        self.word_id = word_id
        self.initial_data = initial_data or {}
        self.controller = WordController()
        
        self.setWindowTitle("단어 수정" if word_id else "새 단어 추가")
        self.setMinimumSize(400, 300)
        self.init_ui()
        
    def init_ui(self):
        # 🚨 수정: QFormLayout import는 상단에서 이미 해결됨
        from PyQt5.QtWidgets import QFormLayout # QFormLayout이 필요합니다.
        
        layout = QFormLayout(self)
        
        self.word_input = QLineEdit(self.initial_data.get("word", ""))
        self.meaning_input = QLineEdit(self.initial_data.get("meaning", ""))
        self.category_input = QLineEdit(self.initial_data.get("category", "기본"))
        self.memo_input = QLineEdit(self.initial_data.get("memo", ""))
        self.favorite_check = QCheckBox("즐겨찾기")
        self.favorite_check.setChecked(self.initial_data.get("is_favorite", False))
        
        layout.addRow("단어 (필수):", self.word_input)
        layout.addRow("의미 (필수):", self.meaning_input)
        layout.addRow("카테고리:", self.category_input)
        layout.addRow("메모:", self.memo_input)
        layout.addRow(self.favorite_check)
        
        # 버튼 영역
        button_layout = QHBoxLayout()
        save_btn = QPushButton("저장")
        save_btn.clicked.connect(self.save_word)
        cancel_btn = QPushButton("취소")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch(1)
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        
        layout.addRow(button_layout)
        
    def save_word(self):
        """입력된 단어 정보를 저장하고 다이얼로그를 닫습니다."""
        word = self.word_input.text().strip()
        meaning = self.meaning_input.text().strip()
        category = self.category_input.text().strip()
        memo = self.memo_input.text().strip()
        is_favorite = self.favorite_check.isChecked()
        
        if not word or not meaning:
            QMessageBox.warning(self, "입력 오류", "단어와 의미는 반드시 입력해야 합니다.")
            return

        is_success = False
        if self.word_id is None:
            # 추가 모드
            is_success = self.controller.add_word(word, meaning, category, memo)
            msg = "추가"
        else:
            # 수정 모드
            is_success = self.controller.update_word(self.word_id, word, meaning, category, memo, is_favorite)
            msg = "수정"
            
        if is_success:
            QMessageBox.information(self, "성공", f"단어가 성공적으로 {msg}되었습니다.")
            self.accept() # QDialog.Accepted 반환하며 다이얼로그 닫기
        else:
            QMessageBox.critical(self, "오류", f"단어 {msg} 중 오류가 발생했습니다. 로그를 확인해주세요.")