import os
import sys
from subprocess import Popen
import datetime
import logging

from PySide6.QtCore import QCoreApplication, Qt, QThreadPool
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QLabel,
    QPushButton,
    QSpinBox,
    QWidget,
    QMainWindow,
    QGridLayout,
    QApplication,
    QWidget,
    QCheckBox,
    QMessageBox,
)
from PySide6.QtGui import QIcon, QAction

from utils import resource_path
from schemas import SearchCriteria
from worker import Worker
from updater.update_checker import check_for_updates
from updater.worker import Worker as UpdateWorker
from updater.version import APP_VERSION
from update_dialog import UpdateDialog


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

        central = QWidget()
        self.centralLayout = QGridLayout()
        central.setLayout(self.centralLayout)
        self.setCentralWidget(central)

        self.createMenuBar()
        self.createChargesLayout()
        self.createProfitLayout()
        self.createDaysToMaturityLayout()
        self.createCheckBoxesLayout()
        self.createButtonsLayout()
        self.progressLabel = QLabel()

        self.centralLayout.addLayout(self.chargesLayout, 0, 0)
        self.centralLayout.addLayout(self.profiLayout, 1, 0)
        self.centralLayout.addLayout(self.daysToMaturityLayout, 2, 0)
        self.centralLayout.addLayout(self.checkBoxesLayout, 3, 0)
        self.centralLayout.addLayout(self.buttonsLayout, 4, 0)
        self.centralLayout.addWidget(self.progressLabel, 5, 0)

        self.start_update_check()

        self.retranslateUi()
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def start_update_check(self) -> None:
        worker = UpdateWorker(check_for_updates)
        worker.signals.finished.connect(self.on_update_check_finished)
        QThreadPool.globalInstance().start(worker)

    def on_update_check_finished(self, release) -> None:
        if not release:
            return

        self.update_dialog = UpdateDialog(release, self)
        self.update_dialog.show()

    def createMenuBar(self) -> None:
        menubar = self.menuBar()

        # File
        self.fileMenu = menubar.addMenu("")

        self.exitAction = QAction("")
        self.exitAction.triggered.connect(self.close)

        self.fileMenu.addAction(self.exitAction)

        # About
        self.helpMenu = menubar.addMenu("")

        self.aboutAction = QAction("")
        self.aboutAction.triggered.connect(self.show_about)

        self.helpMenu.addAction(self.aboutAction)

    def show_about(self) -> None:
        QMessageBox.about(
            self,
            "О приложении",
            f"""
            MOEX Bond Analyzer by n1tr0xs
            https://github.com/n1tr0xs/moex-bond-analyzer
            Версия: {APP_VERSION}
            """,

        )

    def createChargesLayout(self) -> None:
        # Налоги и комиссии
        self.chargesLayout = QGridLayout()
        self.chargesLabel = QLabel()
        self.chargesLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Налог
        self.taxLabel = QLabel()
        self.taxLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.taxDoubleSpinBox = QDoubleSpinBox()
        self.taxDoubleSpinBox.setMinimum(0)
        self.taxDoubleSpinBox.setMaximum(10**10)
        self.taxDoubleSpinBox.setValue(13)

        # Комиссия брокера
        self.commissionLabel = QLabel()
        self.commissionLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.commissionDoubleSpinBox = QDoubleSpinBox()
        self.commissionDoubleSpinBox.setMinimum(0)
        self.commissionDoubleSpinBox.setMaximum(10**10)
        self.commissionDoubleSpinBox.setValue(0.25)

        # Размещение
        self.chargesLayout.addWidget(self.chargesLabel, 0, 0, 1, 2)
        self.chargesLayout.addWidget(self.taxLabel, 1, 0)
        self.chargesLayout.addWidget(self.commissionLabel, 1, 1)
        self.chargesLayout.addWidget(self.taxDoubleSpinBox, 2, 0)
        self.chargesLayout.addWidget(self.commissionDoubleSpinBox, 2, 1)

    def createProfitLayout(self) -> None:
        # Доходность
        self.profiLayout = QGridLayout()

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
        self.profiLayout.addWidget(self.minBondProfitLabel, 0, 0, 1, 2)
        self.profiLayout.addWidget(self.minBondYieldLabel, 1, 0)
        self.profiLayout.addWidget(self.minBondXirrLabel, 1, 1)
        self.profiLayout.addWidget(self.minBondYieldDoubleSpinBox, 2, 0)
        self.profiLayout.addWidget(self.minBondXirrDoubleSpinBox, 2, 1)

    def createDaysToMaturityLayout(self) -> None:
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

    def createCheckBoxesLayout(self) -> None:
        # Дополнительная информация
        self.checkBoxesLayout = QGridLayout()

        # Получать ли кредитный рейтинг выпуска
        self.parseCreditScoreCheckBox = QCheckBox()
        self.parseCreditScoreCheckBox.setChecked(True)  # checked by default

        # Получать ли данные по квалификации
        self.parseQualCheckBox = QCheckBox()
        self.parseQualCheckBox.setChecked(True)  # checked by default

        # Размещение
        self.checkBoxesLayout.addWidget(self.parseCreditScoreCheckBox, 0, 0)
        self.checkBoxesLayout.addWidget(self.parseQualCheckBox, 0, 1)

    def createButtonsLayout(self) -> None:
        # Кнопки
        self.buttonsLayout = QGridLayout()
        # Кнопка "Старт"
        self.startWorkButton = QPushButton()
        self.startWorkButton.clicked.connect(self.startWork)
        # Кнопка "Показать файл"
        self.showFileButton = QPushButton()
        self.showFileButton.setEnabled(False)
        # Кнопка "Открыть файл"
        self.openFileButton = QPushButton()
        self.openFileButton.setEnabled(False)

        # Размещение
        self.buttonsLayout.addWidget(self.startWorkButton, 0, 0, 1, 2)
        self.buttonsLayout.addWidget(self.showFileButton, 1, 0)
        self.buttonsLayout.addWidget(self.openFileButton, 1, 1)

    def startWork(self):
        """
        Starts worker with data from input fields.
        """
        # Turn off buttons and checkBoxes to prevent user from changing them while worker is running.
        self.parseCreditScoreCheckBox.setEnabled(False)
        self.parseQualCheckBox.setEnabled(False)
        self.startWorkButton.setEnabled(False)
        self.showFileButton.setEnabled(False)
        self.openFileButton.setEnabled(False)

        parseCreditScore = self.parseCreditScoreCheckBox.isChecked()
        parseQual = self.parseQualCheckBox.isChecked()

        search_criteria = self.get_search_criteria()
        worker = Worker(
            search_criteria,
            should_parse_credit_score=parseCreditScore,
            should_parse_qual=parseQual,
        )

        worker.signals.progress.connect(self.progressLabel.setText)
        worker.signals.error.connect(self.progressLabel.setText)
        worker.signals.finished.connect(self.on_file_ready)

        self.threadpool.start(worker)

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

    def on_file_ready(self, file_name: str):
        """
        Handler for worker finished.
        Turns startWorkButton, showFileButton, openFileButton on.
        Binds showFileButton.clicked to open explorer on excel file.
        Binds openFileButton.clicked to open excel file.

        :param file_name: name of file to highlight in explorer.
        :type file_name: str
        """
        cmd = f"explorer /select,{file_name}"

        self.showFileButton.clicked.connect(lambda: Popen(cmd))
        self.openFileButton.clicked.connect(lambda: os.startfile(file_name))

        self.parseCreditScoreCheckBox.setEnabled(True)
        self.parseQualCheckBox.setEnabled(True)
        self.startWorkButton.setEnabled(True)
        self.showFileButton.setEnabled(True)
        self.openFileButton.setEnabled(True)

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
