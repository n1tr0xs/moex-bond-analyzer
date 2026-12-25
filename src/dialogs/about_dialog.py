from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QStyle,
    QVBoxLayout,
)
from PySide6.QtCore import QCoreApplication, QThreadPool, QUrl
from PySide6.QtGui import QDesktopServices

from dialogs.update_dialog import UpdateDialog
from updater.version import APP_VERSION, REPO_OWNER, REPO_NAME
from updater.worker import Worker as UpdateWorker
from updater.update_checker import check_for_updates


class AboutDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowIcon(QApplication.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation))

        mainLayout = QVBoxLayout(self)

        self.aboutLabel = QLabel()

        # Buttons
        self.buttonsLayout = QHBoxLayout()
        self.openGithubButton = QPushButton()
        self.openGithubButton.clicked.connect(self.open_github)

        self.checkUpdateButton = QPushButton()
        self.checkUpdateButton.clicked.connect(self.check_update)

        self.buttonsLayout.addWidget(self.openGithubButton)
        self.buttonsLayout.addWidget(self.checkUpdateButton)

        mainLayout.addWidget(self.aboutLabel)
        mainLayout.addLayout(self.buttonsLayout)

        self.retranslateUi()
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def check_update(self) -> None:
        worker = UpdateWorker(check_for_updates)
        worker.signals.finished.connect(self.on_update_check_finished)
        QThreadPool.globalInstance().start(worker)

    def open_github(self) -> None:
        url: str = f"https://github.com/{REPO_OWNER}/{REPO_NAME}"
        QDesktopServices.openUrl(QUrl(url))

    def on_update_check_finished(self, release) -> None:
        if not release:
            QMessageBox.information(
                self,
                QCoreApplication.translate("AboutDialog", "Обновление"),
                QCoreApplication.translate("AboutDialog", "У вас установлена последния версия."),
            )
            return
        UpdateDialog(release, self).show()

    def retranslateUi(self):
        self.setWindowTitle(QCoreApplication.translate("AboutDialog", "О приложении"))
        self.aboutLabel.setText(QCoreApplication.translate(
            "AboutDialog",
            f"""MOEX Bond Analyzer by n1tr0xs\nВерсия: {APP_VERSION}""")
        )
        self.openGithubButton.setText(QCoreApplication.translate("AboutDialog", "GitHub"))
        self.checkUpdateButton.setText(QCoreApplication.translate("AboutDialog", "Проверить обновления"))
