from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QApplication,
    QStyle,
    QMessageBox,
)
from PySide6.QtCore import QCoreApplication, QThreadPool

from update_dialog import UpdateDialog
from updater.version import APP_VERSION
from updater.worker import Worker as UpdateWorker
from updater.update_checker import check_for_updates


class AboutDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowIcon(QApplication.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation))

        mainLayout = QVBoxLayout(self)

        self.aboutLabel = QLabel()

        self.checkUpdateButton = QPushButton()
        self.checkUpdateButton.clicked.connect(self.check_update)

        mainLayout.addWidget(self.aboutLabel)
        mainLayout.addWidget(self.checkUpdateButton)

        self.retranslateUi()
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    def check_update(self):
        worker = UpdateWorker(check_for_updates)
        worker.signals.finished.connect(self.on_update_check_finished)
        QThreadPool.globalInstance().start(worker)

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
            f"""MOEX Bond Analyzer by n1tr0xs\nhttps://github.com/n1tr0xs/moex-bond-analyzer\nВерсия: {APP_VERSION}""")
        )
        self.checkUpdateButton.setText(QCoreApplication.translate("AboutDialog", "Проверить обновления"))
