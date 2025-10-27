# 2025-10-27 - 스마트 단어장 - 단어 목록 테이블 모델
# 파일 위치: models/word_table_model.py
# 목적: PyQt QTableView에 단어 목록 데이터를 공급하는 모델

from PyQt5.QtCore import QAbstractTableModel, Qt, QModelIndex

class WordTableModel(QAbstractTableModel):
    """
    QTableView에 표시될 단어 목록의 데이터를 관리하는 모델
    """
    def __init__(self, data=None, headers=None):
        super().__init__()
        self._data = data if data is not None else []
        self._headers = headers if headers is not None else [
            "ID", "단어", "의미", "카테고리", "즐겨찾기", "생성일", "수정일"
        ]

    def set_data(self, data):
        """외부에서 데이터를 업데이트하고 뷰에 갱신을 알립니다."""
        self.beginResetModel()
        self._data = data
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        """테이블 행의 개수를 반환합니다."""
        return len(self._data)

    def columnCount(self, parent=QModelIndex()):
        """테이블 열의 개수를 반환합니다."""
        return len(self._headers)

    def data(self, index, role=Qt.DisplayRole):
        """특정 셀에 표시될 데이터를 반환합니다."""
        if not index.isValid():
            return None
        
        row = index.row()
        col = index.column()
        
        # 실제 데이터는 WordModel에서 튜플 형태로 받아온다고 가정합니다.
        if role == Qt.DisplayRole:
            # 데이터가 튜플일 경우, 인덱스를 벗어나지 않도록 방어 코드 추가
            if row < len(self._data) and col < len(self._data[row]):
                return self._data[row][col]
            return None
        
        # 특정 컬럼에 대해 텍스트 정렬을 왼쪽으로 설정
        if role == Qt.TextAlignmentRole:
            return Qt.AlignLeft | Qt.AlignVCenter
            
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        """테이블 헤더에 표시될 텍스트를 반환합니다."""
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            if section < len(self._headers):
                return self._headers[section]
            return None
        return None

# 필요한 경우, 이 코드를 복사하여 VS Code에서 직접 models/word_table_model.py 파일을 생성하고 저장해 주세요.