from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStyle,
    QTextBrowser,
    QVBoxLayout,
)
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QCoreApplication, QUrl

from updater.update_checker import ReleaseInfo


class UpdateDialog(QDialog):

    def __init__(self, release: ReleaseInfo, parent=None):
        super().__init__(parent)

        self.release: ReleaseInfo = release

        self.setWindowIcon(QApplication.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))

        mainLayout = QVBoxLayout(self)

        self.versionLabel = QLabel()

        self.notesViewer = QTextBrowser()
        self.notesViewer.setMarkdown(release.notes)

        self.buttonsLayout = QHBoxLayout()

        self.downloadReleaseButton = QPushButton()
        self.downloadReleaseButton.clicked.connect(self.download_release)

        self.openReleaseButton = QPushButton()
        self.openReleaseButton.clicked.connect(self.open_release)

        self.buttonsLayout.addWidget(self.downloadReleaseButton)
        self.buttonsLayout.addWidget(self.openReleaseButton)

        mainLayout.addWidget(self.versionLabel)
        mainLayout.addWidget(self.notesViewer)
        mainLayout.addLayout(self.buttonsLayout)

        self.retranslateUi()
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def open_release(self):
        QDesktopServices.openUrl(QUrl(self.release.release_url))

    def download_release(self):
        QDesktopServices.openUrl(QUrl(self.release.download_url))

    def retranslateUi(self):
        self.setWindowTitle(QCoreApplication.translate("UpdateDialog", "Обновление приложения"))
        self.versionLabel.setText(QCoreApplication.translate("UpdateDialog", f"Новая версия: {self.release.version}"))
        self.downloadReleaseButton.setText(QCoreApplication.translate("UpdateDialog", "Скачать с Github"))
        self.openReleaseButton.setText(QCoreApplication.translate("UpdateDialog", "Открыть на Github"))
