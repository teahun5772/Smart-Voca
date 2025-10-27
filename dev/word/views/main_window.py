# 2025-10-27 - 스마트 단어장 - 메인 윈도우 (WordManagementView 연결 수정)
# 파일 위치: views/main_window.py

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QTabWidget, QVBoxLayout,
    QLabel, QStatusBar, QMenuBar, QMenu, QAction, QMessageBox
)
from PyQt5.QtCore import Qt
from views.word_management_view import WordManagementView # <--- WordManagementView 임포트
# from utils.logger import logger  # (오류 원인) 직접 import 대신 get_logger 사용
from utils.logger import get_logger # 초기화된 로거를 가져오는 함수 임포트
import config

# 클래스 외부에서 로거 인스턴스 획득
# main.py에서 initialize_logger가 먼저 호출된 후, 이 함수는 초기화된 로거를 반환합니다.
logger = get_logger()

class MainWindow(QMainWindow):
    """
    메인 윈도우 - 탭 기반 UI
    """
    def __init__(self):
        super().__init__()
        # 오류가 발생했던 지점: 이제 logger는 None이 아닌 인스턴스입니다.
        logger.info("메인 윈도우 초기화 시작") 
        self.init_ui()
        logger.info("메인 윈도우 초기화 완료")

    def init_ui(self):
        """UI 초기화"""
        # 윈도우 기본 설정
        self.setWindowTitle(config.APP_TITLE)
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(1000, 700)

        # 메뉴 바 생성
        self.create_menu_bar()

        # 탭 위젯 생성
        self.create_tabs()

        # 상태 바 생성
        self.create_status_bar()

        logger.info(f"메인 윈도우 UI 초기화 완료 - 크기: {self.width()}x{self.height()}")

    def create_menu_bar(self):
        """메뉴 바 생성"""
        menubar = self.menuBar()

        # 파일 메뉴
        file_menu = menubar.addMenu('파일(&F)')

        exit_action = QAction('종료(&X)', self)
        exit_action.setShortcut('Alt+F4')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # 도움말 메뉴
        help_menu = menubar.addMenu('도움말(&H)')

        about_action = QAction('정보(&A)', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        logger.debug("메뉴 바 생성 완료")

    def create_tabs(self):
        """탭 위젯 생성"""
        # 중앙 위젯으로 탭 위젯 설정
        self.tab_widget = QTabWidget()
        self.setCentralWidget(self.tab_widget)

        # 5개 탭 생성 (단어 관리 탭이 WordManagementView로 교체됨)
        self.word_tab = WordManagementView() # <--- 이 부분이 수정되었습니다!
        self.flashcard_tab = self.create_placeholder_tab("플래시카드 학습")
        self.exam_tab = self.create_placeholder_tab("시험")
        self.stats_tab = self.create_placeholder_tab("통계")
        self.settings_tab = self.create_placeholder_tab("설정")

        # 탭 추가
        self.tab_widget.addTab(self.word_tab, "단어 관리")
        self.tab_widget.addTab(self.flashcard_tab, "플래시카드")
        self.tab_widget.addTab(self.exam_tab, "시험")
        self.tab_widget.addTab(self.stats_tab, "통계")
        self.tab_widget.addTab(self.settings_tab, "설정")

        logger.debug("탭 위젯 생성 완료 - 5개 탭")

    def create_placeholder_tab(self, text):
        """
        임시 탭 생성 (플레이스홀더)

        Args:
            text: 표시할 텍스트

        Returns:
            QWidget: 탭 위젯
        """
        widget = QWidget()
        layout = QVBoxLayout()

        label = QLabel(f"🚧 {text} 기능\n\n개발 예정입니다.")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 18px; color: #666;")

        layout.addWidget(label)
        widget.setLayout(layout)

        return widget

    def create_status_bar(self):
        """상태 바 생성"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # 초기 메시지
        self.status_bar.showMessage(
            f"총 단어: 0개 | 오늘 학습: 0개 | 버전: {config.APP_VERSION}"
        )

        logger.debug("상태 바 생성 완료")

    def show_about(self):
        """정보 다이얼로그 표시"""
        # QMessageBox 임포트 위치를 함수 밖으로 이동했기 때문에 내부 임포트 불필요
        # from PyQt5.QtWidgets import QMessageBox 

        QMessageBox.about(
            self,
            "Smart Vocab Builder 정보",
            f"""
            <h2>{config.APP_TITLE}</h2>
            <p>버전: {config.APP_VERSION}</p>
            <p>영어 단어 학습을 위한 스마트 단어장</p>
            <p>© 2025 All Rights Reserved</p>
            """
        )

    def closeEvent(self, event):
        """윈도우 종료 이벤트 처리"""
        logger.info("메인 윈도우 종료")
        event.accept()