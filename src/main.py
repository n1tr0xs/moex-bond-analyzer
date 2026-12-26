import os
import sys
from subprocess import Popen
from pathlib import Path
import datetime
import logging

from PySide6.QtCore import (
    QCoreApplication,
    Qt,
    QThreadPool,
    QUrl,
    QSettings,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDoubleSpinBox,
    QGridLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtGui import QIcon, QAction, QDesktopServices

from utils import resource_path
from schemas import SearchCriteria
from worker import Worker
from config import DEFAULT_SETTINGS
from dialogs.about_dialog import AboutDialog


# Setting up logging.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s:%(levelname)s - %(message)s",
    datefmt="%d.%m.%Y %H:%M:%S",
    handlers=[
        logging.FileHandler(
            f"{datetime.datetime.now().strftime('%d.%m.%Y')}.log",
            mode="w",
            encoding="utf-8",
        ),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("Main")


class MainWindow(QMainWindow):
    """
    Main window class.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowIcon(QIcon(resource_path("assets/icon.png")))

        self.threadpool = QThreadPool.globalInstance()
        self.settings = QSettings("n1tr0xs", "MOEX Bond Analyzer")

        central = QWidget()
        self.setCentralWidget(central)
        self.centralLayout = QVBoxLayout(central)

        self.create_menu_bar()
        self.create_charges_layout()
        self.create_profit_layout()
        self.create_days_to_maturity_layout()
        self.create_checkboxes_layout()
        self.create_buttons_layout()
        self.progressLabel = QLabel()

        self.centralLayout.addLayout(self.chargesLayout)
        self.centralLayout.addLayout(self.profitLayout)
        self.centralLayout.addLayout(self.daysToMaturityLayout)
        self.centralLayout.addLayout(self.checkBoxesLayout)
        self.centralLayout.addLayout(self.buttonsLayout)
        self.centralLayout.addWidget(self.progressLabel)

        self.retranslateUi()
        self.adjustSize()
        self.setFixedSize(self.sizeHint())
        self.load_settings()

    def start_work(self):
        """
        Starts worker with data from input fields.
        """
        self.set_ui_enabled(False)

        is_parse_credit_score = self.parseCreditScoreCheckBox.isChecked()
        is_parse_qualification = self.parseQualCheckBox.isChecked()

        search_criteria = self.get_search_criteria()
        self.worker = Worker(
            search_criteria,
            should_parse_credit_score=is_parse_credit_score,
            should_parse_qual=is_parse_qualification,
        )

        self.worker.signals.progress.connect(self.progressLabel.setText)
        self.worker.signals.error.connect(self.on_worker_error)
        self.worker.signals.finished.connect(self.on_file_ready)

        self.threadpool.start(self.worker)

    def get_search_criteria(self) -> SearchCriteria:
        """
        Creates search criteria from user input.

        :return: SearchCriteria object.
        :rtype: SearchCriteria
        """
        min_yield = self.minBondYieldDoubleSpinBox.value()
        min_xirr = self.minBondXirrDoubleSpinBox.value()
        min_days = self.minDaysToMaturitySpinBox.value()
        max_days = self.maxDaysToMaturitySpinBox.value() or float("inf")
        tax = self.taxDoubleSpinBox.value() or 0
        commission = self.commissionDoubleSpinBox.value() or 0

        return SearchCriteria(
            min_bond_yield=min_yield,
            min_bond_xirr=min_xirr,
            min_days_to_maturity=min_days,
            max_days_to_maturity=max_days,
            face_units=None,
            tax=tax,
            commission=commission,
        )

    def create_menu_bar(self) -> None:
        menubar = self.menuBar()
        # File
        self.fileMenu = menubar.addMenu("")

        self.exitAction = QAction("")
        self.exitAction.triggered.connect(self.close)

        self.fileMenu.addAction(self.exitAction)

        # Settings
        self.settingsMenu = menubar.addMenu("")

        self.resetSettingsAction = QAction("")
        self.resetSettingsAction.triggered.connect(self.reset_settings)

        self.settingsMenu.addAction(self.resetSettingsAction)

        # About
        self.helpMenu = menubar.addMenu("")

        self.aboutAction = QAction("")
        self.aboutAction.triggered.connect(self.show_about)

        self.helpMenu.addAction(self.aboutAction)

    def show_about(self) -> None:
        AboutDialog(self).exec()

    def create_charges_layout(self) -> None:
        # Налоги и комиссии
        self.chargesLayout = QGridLayout()
        self.chargesLabel = QLabel()
        self.chargesLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Налог
        self.taxLabel = QLabel()
        self.taxLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.taxDoubleSpinBox = QDoubleSpinBox()
        self.taxDoubleSpinBox.setMinimum(0)

        # Комиссия брокера
        self.commissionLabel = QLabel()
        self.commissionLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.commissionDoubleSpinBox = QDoubleSpinBox()
        self.commissionDoubleSpinBox.setMinimum(0)

        # Размещение
        self.chargesLayout.addWidget(self.chargesLabel, 0, 0, 1, 2)
        self.chargesLayout.addWidget(self.taxLabel, 1, 0)
        self.chargesLayout.addWidget(self.commissionLabel, 1, 1)
        self.chargesLayout.addWidget(self.taxDoubleSpinBox, 2, 0)
        self.chargesLayout.addWidget(self.commissionDoubleSpinBox, 2, 1)

    def create_profit_layout(self) -> None:
        # Доходность
        self.profitLayout = QGridLayout()

        # "Минимальная доходность"
        self.minBondProfitLabel = QLabel()
        self.minBondProfitLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Линейная
        self.minBondYieldLabel = QLabel()
        self.minBondYieldLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.minBondYieldDoubleSpinBox = QDoubleSpinBox()
        self.minBondYieldDoubleSpinBox.setMinimum(0)
        self.minBondYieldDoubleSpinBox.setMaximum(10**10)

        # Амортизационная
        self.minBondXirrLabel = QLabel()
        self.minBondXirrLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.minBondXirrDoubleSpinBox = QDoubleSpinBox()
        self.minBondXirrDoubleSpinBox.setMinimum(0)
        self.minBondXirrDoubleSpinBox.setMaximum(10**10)

        # Размещение
        self.profitLayout.addWidget(self.minBondProfitLabel, 0, 0, 1, 2)
        self.profitLayout.addWidget(self.minBondYieldLabel, 1, 0)
        self.profitLayout.addWidget(self.minBondXirrLabel, 1, 1)
        self.profitLayout.addWidget(self.minBondYieldDoubleSpinBox, 2, 0)
        self.profitLayout.addWidget(self.minBondXirrDoubleSpinBox, 2, 1)

    def create_days_to_maturity_layout(self) -> None:
        # "Дней до погашения"
        self.daysToMaturityLayout = QGridLayout()

        self.daysToMaturityLabel = QLabel()
        self.daysToMaturityLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Минимум дней до погашения
        self.minDaysToMaturityLabel = QLabel()
        self.minDaysToMaturityLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.minDaysToMaturitySpinBox = QSpinBox()
        self.minDaysToMaturitySpinBox.setMinimum(0)
        self.minDaysToMaturitySpinBox.setMaximum(10**6)
        # Максимум дней до погашения
        self.maxDaysToMaturityLabel = QLabel()
        self.maxDaysToMaturityLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.maxDaysToMaturitySpinBox = QSpinBox()
        self.maxDaysToMaturitySpinBox.setMinimum(0)
        self.maxDaysToMaturitySpinBox.setMaximum(10**6)

        # Размещение
        self.daysToMaturityLayout.addWidget(self.daysToMaturityLabel, 0, 0, 1, 2)
        self.daysToMaturityLayout.addWidget(self.minDaysToMaturityLabel, 1, 0)
        self.daysToMaturityLayout.addWidget(self.maxDaysToMaturityLabel, 1, 1)
        self.daysToMaturityLayout.addWidget(self.minDaysToMaturitySpinBox, 2, 0)
        self.daysToMaturityLayout.addWidget(self.maxDaysToMaturitySpinBox, 2, 1)

    def create_checkboxes_layout(self) -> None:
        # Дополнительная информация
        self.checkBoxesLayout = QGridLayout()

        # Получать ли кредитный рейтинг выпуска
        self.parseCreditScoreCheckBox = QCheckBox()
        self.parseCreditScoreCheckBox.setChecked(True)

        # Получать ли данные по квалификации
        self.parseQualCheckBox = QCheckBox()
        self.parseQualCheckBox.setChecked(True)

        # Размещение
        self.checkBoxesLayout.addWidget(self.parseCreditScoreCheckBox, 0, 0)
        self.checkBoxesLayout.addWidget(self.parseQualCheckBox, 0, 1)

    def create_buttons_layout(self) -> None:
        # Кнопки
        self.buttonsLayout = QGridLayout()
        # Кнопка "Старт"
        self.startWorkButton = QPushButton()
        self.startWorkButton.clicked.connect(self.start_work)
        # Кнопка "Показать файл"
        self.showFileButton = QPushButton()
        self.showFileButton.clicked.connect(self.show_report)
        self.showFileButton.setEnabled(False)
        # Кнопка "Открыть файл"
        self.openFileButton = QPushButton()
        self.openFileButton.clicked.connect(self.open_report)
        self.openFileButton.setEnabled(False)
        # Размещение
        self.buttonsLayout.addWidget(self.startWorkButton, 0, 0, 1, 2)
        self.buttonsLayout.addWidget(self.showFileButton, 1, 0)
        self.buttonsLayout.addWidget(self.openFileButton, 1, 1)

    def on_file_ready(self, file_name: str):
        """
        Handler for worker finished.
        Turns startWorkButton, showFileButton, openFileButton on.
        Binds showFileButton.clicked to open explorer on excel file.
        Binds openFileButton.clicked to open excel file.

        :param file_name: name of file to highlight in explorer.
        :type file_name: str
        """
        self.report_file = file_name
        self.set_ui_enabled(True)

    def on_worker_error(self, text: str) -> None:
        self.progressLabel.setText(text)
        self.set_ui_enabled(True)

    def show_report(self) -> None:
        if not hasattr(self, 'report_file'):
            return
        Popen(["explorer", f"/select,{os.path.abspath(self.report_file)}"])

    def open_report(self) -> None:
        if not hasattr(self, "report_file"):
            return

        path = Path(self.report_file).resolve()

        if not path.is_file():
            logger.error(f"Файл отчета не найден: {path}")
            self.progressLabel.setText("Файл отчёта не найден")
            return

        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            logger.error(f"Не удалось открыть файл отчета: {path}")
            self.progressLabel.setText("Не удалось открыть файл отчёта")

    def set_ui_enabled(self, flag: bool) -> None:
        self.parseCreditScoreCheckBox.setEnabled(flag)
        self.parseQualCheckBox.setEnabled(flag)
        self.startWorkButton.setEnabled(flag)

        if flag and hasattr(self, "report_file"):
            self.showFileButton.setEnabled(flag)
            self.openFileButton.setEnabled(flag)

    def closeEvent(self, event):
        self.save_settings()
        return super().closeEvent(event)

    def save_settings(self) -> None:
        self.settings.setValue(
            "tax", self.taxDoubleSpinBox.value()
        )
        self.settings.setValue(
            "commission", self.commissionDoubleSpinBox.value()
        )
        self.settings.setValue(
            "min_bond_yield", self.minBondYieldDoubleSpinBox.value()
        )
        self.settings.setValue(
            "min_bond_xirr", self.minBondXirrDoubleSpinBox.value()
        )
        self.settings.setValue(
            "min_days", self.minDaysToMaturitySpinBox.value()
        )
        self.settings.setValue(
            "max_days", self.maxDaysToMaturitySpinBox.value()
        )
        self.settings.setValue(
            "parse_credit_score", self.parseCreditScoreCheckBox.isChecked()
        )
        self.settings.setValue(
            "parse_qualification", self.parseQualCheckBox.isChecked()
        )
        self.settings.setValue(
            "geometry", self.saveGeometry()
        )

    def load_settings(self) -> None:
        self.taxDoubleSpinBox.setValue(
            self.settings.value("tax", DEFAULT_SETTINGS["tax"], type=float)
        )
        self.commissionDoubleSpinBox.setValue(
            self.settings.value("commission", DEFAULT_SETTINGS["commission"], type=float)
        )
        self.minBondYieldDoubleSpinBox.setValue(
            self.settings.value("min_bond_yield", DEFAULT_SETTINGS["min_bond_yield"], type=float)
        )
        self.minBondXirrDoubleSpinBox.setValue(
            self.settings.value("min_bond_xirr", DEFAULT_SETTINGS["min_bond_xirr"], type=float)
        )
        self.minDaysToMaturitySpinBox.setValue(
            self.settings.value("min_days", DEFAULT_SETTINGS["min_days"], type=int)
        )
        self.maxDaysToMaturitySpinBox.setValue(
            self.settings.value("max_days", DEFAULT_SETTINGS["max_days"], type=int)
        )
        self.parseCreditScoreCheckBox.setChecked(
            self.settings.value("parse_credit_score", DEFAULT_SETTINGS["parse_credit_score"], type=bool)
        )
        self.parseQualCheckBox.setChecked(
            self.settings.value("parse_qualification", DEFAULT_SETTINGS["parse_qualification"], type=bool)
        )

        geometry = self.settings.value("geometry")
        if geometry is not None:
            self.restoreGeometry(geometry)

    def reset_settings(self) -> None:
        reply = QMessageBox.question(
            self,
            QCoreApplication.translate("MainWindow.ResetSettings", "Сброс настроек"),
            QCoreApplication.translate("MainWindow.ResetSettings", "Вы действительно хотите сбросить все настройки?"),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        self.taxDoubleSpinBox.setValue(
            DEFAULT_SETTINGS["tax"]
        )
        self.commissionDoubleSpinBox.setValue(
            DEFAULT_SETTINGS["commission"]
        )
        self.minBondYieldDoubleSpinBox.setValue(
            DEFAULT_SETTINGS["min_bond_yield"]
        )
        self.minBondXirrDoubleSpinBox.setValue(
            DEFAULT_SETTINGS["min_bond_xirr"]
        )
        self.minDaysToMaturitySpinBox.setValue(
            DEFAULT_SETTINGS["min_days"]
        )
        self.maxDaysToMaturitySpinBox.setValue(
            DEFAULT_SETTINGS["max_days"]
        )
        self.parseCreditScoreCheckBox.setChecked(
            DEFAULT_SETTINGS["parse_credit_score"]
        )
        self.parseQualCheckBox.setChecked(
            DEFAULT_SETTINGS["parse_qualification"]
        )

        self.save_settings()
        logger.info("Настройки сброшены")
        self.progressLabel.setText("Настройки сброшены")

    def retranslateUi(self):
        self.setWindowTitle(
            QCoreApplication.translate("MainWindow", "MOEX Bonds Analyzer by n1tr0xs")
        )
        self.chargesLabel.setText(
            QCoreApplication.translate("MainWindow", "Налоги и комиссии")
        )
        self.taxLabel.setText(
            QCoreApplication.translate("MainWindow", "Налог")
        )
        self.commissionLabel.setText(
            QCoreApplication.translate("MainWindow", "Комиссия")
        )
        self.minBondProfitLabel.setText(
            QCoreApplication.translate("MainWindow", "Минимальная доходность")
        )
        self.minBondYieldLabel.setText(
            QCoreApplication.translate("MainWindow", "Линейная")
        )
        self.minBondYieldDoubleSpinBox.setToolTip(
            QCoreApplication.translate("MainWindow", "Доходность без учета амортизации,\nформула: `((номинал + купонный доход) / цена - 1) / дней до погашения * 365 * 100`")
        )
        self.minBondXirrDoubleSpinBox.setToolTip(
            QCoreApplication.translate("MainWindow", "Доходность с учетом амортизации,\nформула: `(((номинал + купонный доход) / цена) ** (365 / дней до погашения) - 1) * 100`")
        )
        self.minBondXirrLabel.setText(
            QCoreApplication.translate("MainWindow", "Амортизационная")
        )
        self.daysToMaturityLabel.setText(
            QCoreApplication.translate("MainWindow", "Дней до погашения")
        )
        self.minDaysToMaturityLabel.setText(
            QCoreApplication.translate("MainWindow", "Минимум")
        )
        self.maxDaysToMaturityLabel.setText(
            QCoreApplication.translate("MainWindow", "Максимум")
        )
        self.parseCreditScoreCheckBox.setText(
            QCoreApplication.translate("MainWindow", "Узнать кредитный рейтинг")
        )
        self.parseCreditScoreCheckBox.setToolTip(
            QCoreApplication.translate("MainWindow", "Данные берутся с сайта smart-lab.ru.\nМожет занять много времени")
        )
        self.parseQualCheckBox.setText(
            QCoreApplication.translate("MainWindow", "Узнать требования к квалификации")
        )
        self.parseQualCheckBox.setToolTip(
            QCoreApplication.translate("MainWindow", "Данные берутся с биржи MOEX.\nМожет занять много времени")
        )
        self.startWorkButton.setText(
            QCoreApplication.translate("MainWindow", "Старт")
        )
        self.showFileButton.setText(
            QCoreApplication.translate("MainWindow", "Показать файл отчета")
        )
        self.openFileButton.setText(
            QCoreApplication.translate("MainWindow", "Открыть файл отчета")
        )
        self.progressLabel.setText(
            QCoreApplication.translate("MainWindow", "Готово к работе")
        )
        self.fileMenu.setTitle(
            QCoreApplication.translate("MainWindow", "Файл")
        )
        self.exitAction.setText(
            QCoreApplication.translate("MainWindow", "Выход")
        )
        self.settingsMenu.setTitle(
            QCoreApplication.translate("MainWindow", "Настройки")
        )
        self.resetSettingsAction.setText(
            QCoreApplication.translate("MainWindow", "Сбросить настройки")
        )
        self.helpMenu.setTitle(
            QCoreApplication.translate("MainWindow", "Справка")
        )
        self.aboutAction.setText(
            QCoreApplication.translate("MainWindow", "О приложении")
        )


if __name__ == "__main__":
    app = QApplication([])
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon(resource_path("assets/icon.png")))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
