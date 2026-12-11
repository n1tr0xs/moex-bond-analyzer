from bs4 import BeautifulSoup

from networker import NetWorker


class SmartLabParser(NetWorker):
    def __init__(self):
        super().__init__()
        self.REQUESTS_DELAY = round(60 / 60, 1)

    def get_max_page(self) -> int:
        """
        Returns page count on smart-lab.ru/q/bonds
        """
        url = "https://smart-lab.ru/q/bonds/order_by_val_to_day/desc/page1/"
        response = self._send_request(url)
        if not response:
            return 0
        soup = BeautifulSoup(response.text, 'lxml')
        try:
            max_page = int(
                soup
                .find_all('a', class_='pager__link pager__link--arrow')[-1]
                .get('href')
                .split('/')[-2][4:]
            )
        except Exception as e:
            self.logger.error("Ошибка при получении количества страниц на smart-lab.ru")
            self.logger.exception(e)
        return max_page or 0

    def parse_page(self, page_num: int) -> dict:
        """
        Parses page of smart-lab.ru/q/bonds.
        Returns dictionary in format `ISIN: credit_score`.

        :param page_num: Page number to parse.
        :type page_num: int
        """
        self.logger.info(f"Получение таблицы со страницы {page_num}.")
        url = f"https://smart-lab.ru/q/bonds/order_by_val_to_day/desc/page{page_num}/"
        response = self._send_request(url)
        if not response:
            return {}
        soup = BeautifulSoup(response.text, 'lxml')

        ISIN_Score = {}

        names_tds = soup.find_all('td', class_='trades-table__name')
        scores_tds = soup.find_all('td', class_='bond-rating')
        for n_td, s_td in zip(names_tds, scores_tds):
            href = n_td.find('a').get('href')
            ISIN = href.split('/')[-2]
            score = s_td.text

            ISIN_Score[ISIN] = score

        return ISIN_Score
