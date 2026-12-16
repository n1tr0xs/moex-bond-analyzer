import logging

from PySide6.QtCore import QObject, Signal, QRunnable, Slot

from moex import MOEX_API
from smartlab import SmartLabParser
from excel import ExcelBook
from schemas import SearchCriteria
import utils


class WorkerSignals(QObject):
    """
    Docstring for WorkerSignals

    Defines the signals available from a running worker thread.
    Supported signals are:

    finished
        Name of the created file.
    error
        str
    progress
        Percent of work completed.
    """

    finished = Signal(str)
    progress = Signal(str)
    error = Signal(str)


class Worker(QRunnable):
    """
    Worker to be runned in thread.
    """

    def __init__(self, search_criteria: SearchCriteria, should_parse_credit_score: bool = False, should_parse_qual: bool = False, parent=None):
        """
        Initialize the Worker.

        :param search_criteria: Search criterias for bonds filtering.
        :type search_criteria: SearchCriteria
        :param parse_credit_score: Flag to parse bond credit score.
        :type parse_credit_score: bool
        :param parse_qual: Flag to parse qualification requirements.
        :type parse_qual: bool
        :param parent: QT parent.
        """
        super().__init__(parent)
        self._step = 0

        self.should_parse_credit_score = should_parse_credit_score
        self.should_parse_qual = should_parse_qual
        self.search_criteria = search_criteria
        self.moex_api = MOEX_API()
        self.signals = WorkerSignals()

        self.logger = logging.getLogger(self.__class__.__name__)

    @staticmethod
    def guarded(func):
        def wrapper(self, *args, **kwargs):
            try:
                return func(self, *args, **kwargs)
            except Exception as e:
                self.logger.exception(e)
                self.signals.error.emit(str(e))

        return wrapper

    def emit_progress(self, text: str):
        """
        Emits progress.
        """

        self.signals.progress.emit(text)

    @Slot()
    @guarded
    def run(self):
        """
        Does worker steps:
            - Receive bonds.
            - Sets Tax and Commission for bonds.
            - Filter bonds.
            - Parse qualification requirements.
            - Parse credit scores.
            - Sort bond by approximate yield.
            - Save bonds information to excel file.
        """
        self.logger.info(f"Начало работы")

        self.emit_progress("Обработка данных с биржи...")
        bonds = self.moex_api.get_bonds()

        self.emit_progress("Установка налога и коммиссии для облигаций...")
        for bond in bonds:
            bond.tax = self.search_criteria.tax
            bond.commission = self.search_criteria.commission

        self.emit_progress("Проверка облигаций соответствию условий...")
        bonds = utils.filter_bonds(bonds, self.search_criteria)

        if self.should_parse_credit_score:
            self.parse_credit_score(bonds)

        if self.should_parse_qual:
            self.parse_qual(bonds)

        self.emit_progress("Сортировка облигаций по годовой доходности...")
        bonds.sort(key=lambda b: -b.approximate_yield)

        self.emit_progress("Создание файла отчета...")
        book = ExcelBook()
        book.write_bonds(bonds)

        self.emit_progress("Работа завершена")
        self.logger.info(f"Конец работы")
        self.signals.finished.emit(book.file_name)

    def parse_credit_score(self, bonds):
        """
        Parses credit scores for given bonds.
        Uses site smart-lab.ru.
        Changes given list of bonds in-place.

        :param bonds: List of bonds.
        :type bonds: list[Bond]
        """
        smartlab_parser = SmartLabParser()
        self.emit_progress(f"Получение данных со smart-lab.ru ...")
        max_page = smartlab_parser.get_max_page()

        ISIN_Score = {}
        for i in range(1, max_page + 1):
            self.emit_progress(f"Получение данных со smart-lab.ru ({i}/{max_page})...")
            try:
                ISIN_Score.update(smartlab_parser.parse_page(i))
            except Exception as e:
                self.logger.error(f"Ошибка при разборе страницы {i}.")
                self.logger.exception(e)

        for i, bond in enumerate(bonds, start=1):
            self.emit_progress(f"Получение кредитного рейтинга выпуска {bond.ISIN} ({i}/{len(bonds)})...")
            self.logger.info(f"Получение кредитного рейтинга выпуска {bond.ISIN} ({i}/{len(bonds)}).")
            bond.credit_score = ISIN_Score.get(bond.ISIN, 'Неизвестно')

    def parse_qual(self, bonds):
        """
        Parses qualification requirements for given bonds.
        Uses site moex.com.
        Changes given list of bonds in-place.

        :param bonds: List of bonds.
        :type bonds: list[Bond]
        """
        for i, bond in enumerate(bonds, start=1):
            self.emit_progress(f"Получение требований к квалификации выпуска {bond.ISIN} ({i}/{len(bonds)})")
            self.logger.info(f"Получение требований к квалификации выпуска {bond.ISIN} ({i}/{len(bonds)}).")
            bond.is_qual = self.moex_api.check_bond_qual(bond.ISIN)
