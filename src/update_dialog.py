from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QTextBrowser,
    QApplication,
    QStyle
)

from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QCoreApplication, QUrl


class UpdateDialog(QDialog):

    def __init__(self, release, parent=None):
        super().__init__(parent)
        
        self.setWindowIcon(QApplication.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))

        self.release = release

        mainLayout = QVBoxLayout(self)

        self.versionLabel = QLabel()
        mainLayout.addWidget(self.versionLabel)

        self.notesViewer = QTextBrowser()
        self.notesViewer.setPlainText(release.notes)
        mainLayout.addWidget(self.notesViewer)

        self.openReleaseButton = QPushButton()

        mainLayout.addWidget(self.openReleaseButton)

        self.openReleaseButton.clicked.connect(self.open_release)

        self.retranslateUi()
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def open_release(self):
        QDesktopServices.openUrl(QUrl(self.release.release_url))

    def retranslateUi(self):
        self.setWindowTitle(QCoreApplication.translate("UpdateWindow", "Обновление приложения"))
        self.versionLabel.setText(QCoreApplication.translate("UpdateWindow", f"Новая версия: {self.release.version}"))
        self.openReleaseButton.setText(QCoreApplication.translate("UpdateWindow", "Открыть на Github"))
