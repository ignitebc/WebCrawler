from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QCheckBox
from PyQt5.QtCore import Qt
import sys
import time
import threading
import os
from PyQt5.QtWidgets import QDialog, QLabel, QVBoxLayout, QMessageBox
from PyQt5.QtCore import QThread, pyqtSignal

from apt_algo import algo

def resource_path(relative_path: str) -> str:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)

# 기존: mainpage = uic.loadUiType("craw_UI.ui")[0]
mainpage = uic.loadUiType(resource_path("craw_UI.ui"))[0]


class ProgressDialog(QDialog):
    def __init__(self, parent=None, text="작업을 진행중입니다...."):
        super().__init__(parent)
        self.setWindowTitle("처리 중")
        self.setModal(True)
        self.setFixedSize(320, 110)

        layout = QVBoxLayout(self)
        self.label = QLabel(text, self)
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        self.setLayout(layout)


class CrawlWorker(QThread):
    finished_one = pyqtSignal(str)     
    failed_one = pyqtSignal(str, str)  
    all_done = pyqtSignal()

    def __init__(self, dong_codes, max_workers=10, timeout=10, parent=None):
        super().__init__(parent)
        self.dong_codes = list(dong_codes)
        self.max_workers = max_workers
        self.timeout = timeout

    def run(self):
        for dongCode in self.dong_codes:
            try:
                worker_algo = algo(max_workers=self.max_workers, req_timeout=self.timeout)
                worker_algo.get_apt_list(dongCode)
                self.finished_one.emit(str(dongCode))
            except Exception as e:
                self.failed_one.emit(str(dongCode), str(e))
        self.all_done.emit()


class FirstMain(QMainWindow, mainpage):
    def __init__(self):
        super().__init__()
        self.move(20, 20)
        self.setupUi(self)
        self.setWindowTitle("real_estate")
        self.stackedWidget.setCurrentIndex(0)
        self.show()

        # time_label thread
        t = threading.Thread(target=self.print_time, args=(1,), daemon=True)
        t.start()

        # gridLayout setting
        self.buttons_per_row = 3
        self.row = 0
        self.col = 0

        self.setting_layout(self.gridlayout_map)
        self.map_buttons = {}
        self.setting_layout(self.gridlayout)
        self.city_buttons = {}
        self.setting_layout(self.gridlayout2)
        self.dong_buttons = {}
        self.algo_instance = algo()

        # 첫 화면 로딩
        self.map = self.algo_instance.first_Page()
        self.setting_page(self.map)

        # button events
        self.bt_home.clicked.connect(self.return_Home)
        self.bt_home2.clicked.connect(self.return_Home)
        self.bt_search.clicked.connect(self.thread_start)

        self.m_check_dong_code = []
        self.m_checkboxes = []

        self._is_running = False

        # progress dialog / worker
        self._progress_dialog = None
        self._worker = None
        self._done_count = 0
        self._fail_count = 0

        # dong code -> name mapping (중요)
        self.dong_code_to_name = {}

    def setting_layout(self, layout):
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(10)

    def setting_page(self, map_dict):
        for number, city in map_dict.items():
            button = QPushButton(city)
            button.setStyleSheet("""
                QPushButton {
                    color: white;
                    background-color: rgb(58, 134, 255);
                    border-radius: 15px;
                    height: 30px;
                }
            """)
            button.clicked.connect(lambda checked, cityCode=number: self.search_Start(cityCode))
            self.gridlayout_map.addWidget(button, self.row, self.col)
            self.city_buttons[city] = button

            self.col += 1
            if self.col >= self.buttons_per_row:
                self.col = 0
                self.row += 1

    def search_Start(self, number):
        self.city_Number = number
        self.stackedWidget.setCurrentIndex(1)

        self.dictionary = self.algo_instance.get_city_method(self.city_Number)
        self.row = 0
        self.col = 0

        for city, code in self.dictionary.items():
            button = QPushButton(city)
            button.setStyleSheet("""
                QPushButton {
                    color: white;
                    background-color: rgb(58, 134, 255);
                    border-radius: 15px;
                    height: 30px;
                }
            """)
            button.clicked.connect(lambda checked, cityCode=code: self.city_button_clicked_method(cityCode))
            self.gridlayout.addWidget(button, self.row, self.col)
            self.city_buttons[city] = button

            self.col += 1
            if self.col >= self.buttons_per_row:
                self.col = 0
                self.row += 1

    def city_button_clicked_method(self, cityCode):
        self.stackedWidget.setCurrentIndex(2)
        self.dong_dictionary = self.algo_instance.get_dong_info(cityCode)
        self.dong_code_to_name = {str(v): str(k) for k, v in self.dong_dictionary.items()}

        self.row = 0
        self.col = 0

        for dong, number in self.dong_dictionary.items():
            button = QPushButton(dong)
            button.setStyleSheet("""
                QPushButton {
                    color: white;
                    background-color: rgb(58, 134, 255);
                    border-radius: 15px;
                    height: 30px;
                }
            """)
            self.gridlayout2.addWidget(button, self.row, self.col)
            self.dong_buttons[dong] = button

            checkbox = QCheckBox()
            checkbox.stateChanged.connect(lambda state, dongCode=number: self.update_check_dong_code(state, dongCode))
            self.gridlayout2.addWidget(checkbox, self.row, self.col + 1)
            self.m_checkboxes.append(checkbox)

            self.col += 2
            if self.col >= self.buttons_per_row:
                self.col = 0
                self.row += 1

    def update_check_dong_code(self, state, dongCode):
        dongCode = str(dongCode)

        if state == Qt.Checked:
            if len(self.m_check_dong_code) < 5 and dongCode not in self.m_check_dong_code:
                self.m_check_dong_code.append(dongCode)
        elif state == Qt.Unchecked:
            if dongCode in self.m_check_dong_code:
                self.m_check_dong_code.remove(dongCode)

        checked_boxes = sum(1 for cb in self.m_checkboxes if cb.isChecked())
        disable = (checked_boxes >= 5)

        for cb in self.m_checkboxes:
            if not cb.isChecked():
                cb.setEnabled(not disable)

    def thread_start(self):
        if self._is_running:
            return

        if not self.m_check_dong_code:
            QMessageBox.information(self, "알림", "동을 최소 1개 이상 선택하세요.")
            return

        self._is_running = True
        self.bt_search.setEnabled(False)

        # 진행 상태 초기화
        self._done_count = 0
        self._fail_count = 0
        total = len(self.m_check_dong_code)

        # 진행중 다이얼로그 표시
        self._progress_dialog = ProgressDialog(self, text=f"작업을 진행중입니다.... (0/{total})")
        self._progress_dialog.show()

        # 워커 시작
        self._worker = CrawlWorker(self.m_check_dong_code, max_workers=10, timeout=10, parent=self)

        # 신호 연결: UI 업데이트는 반드시 메인(UI) 스레드에서 수행됨
        self._worker.finished_one.connect(self._on_finished_one)
        self._worker.failed_one.connect(self._on_failed_one)
        self._worker.all_done.connect(self._on_all_done)

        self._worker.start()

    def return_Home(self):
        while self.gridlayout.count() > 0:
            item = self.gridlayout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        while self.gridlayout2.count() > 0:
            item = self.gridlayout2.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self.m_checkboxes.clear()
        self.stackedWidget.setCurrentIndex(0)
        self.m_check_dong_code.clear()

    def print_time(self, interval):
        while True:
            current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            self.time_label.setText(current_time)
            self.time_label_2.setText(current_time)
            self.time_label_3.setText(current_time)
            time.sleep(interval)

    def _dong_name(self, dongCode: str) -> str:
        return self.dong_code_to_name.get(str(dongCode), str(dongCode))

    def _on_finished_one(self, dongCode: str):
        self._done_count += 1
        total = len(self.m_check_dong_code)

        dong_name = self._dong_name(dongCode)

        if self._progress_dialog:
            self._progress_dialog.label.setText(
                f"작업을 진행중입니다.... ({self._done_count}/{total})\n(완료: {dong_name})"
            )

    def _on_failed_one(self, dongCode: str, err: str):
        self._fail_count += 1

        dong_name = self._dong_name(dongCode)

        if self._progress_dialog:
            self._progress_dialog.label.setText(f"작업을 진행중입니다....\n(실패: {dong_name})")


    def _on_all_done(self):
        if self._progress_dialog:
            self._progress_dialog.close()
            self._progress_dialog = None

        self._is_running = False
        self.bt_search.setEnabled(True)

        total = len(self.m_check_dong_code)
        done = self._done_count
        fail = self._fail_count

        if fail == 0:
            QMessageBox.information(self, "완료", f"완료되었습니다. ({done}/{total})")
        else:
            QMessageBox.warning(self, "완료", f"완료되었습니다. 성공 {done}/{total}, 실패 {fail}건")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    myWindow = FirstMain()
    myWindow.show()
    app.exec_()
