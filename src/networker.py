import datetime
import time
import logging
import requests

import utils


class NetWorker:
    def __init__(self):
        self.last_request = None

        self.session = self._create_session()
        self.logger = logging.getLogger(self.__class__.__name__)

    def _create_session(self):
        session = requests.Session()
        session.verify = utils.resource_path("certs\\russian_trusted_root_ca_pem.crt")

        return session

    def _get_json(self, url: str, params: dict | None = None) -> dict:
        """
        Returns JSON from the specified URL, taking into account the delay between requests.

        :param url: URL to make request.
        :type url: str
        :param params: Params for request.
        :type params: dict | None
        :return: Dictionary generated from the response JSON.
        :rtype: dict
        """
        response = self._send_request(url, params=params)
        if not response:
            return {}
        return self._parse_json(response)

    def _parse_json(self, response: requests.Response) -> dict:
        """
        Parse JSON from HTTP response safely.

        :param response: Response object to parse.
        :type response: requests.Response
        :return: Parsed JSON as dict or empty dict if failed.
        :rtype: dict
        """
        try:
            return response.json()
        except Exception as e:
            self.logger.warning(f"Не удалось получить json.")
            self.logger.exception(e)
            return {}

    def _send_request(
        self, url: str, params: dict | None = None
    ) -> requests.Response | None:
        """
        Send GET request to specified URL with specified params.

        :param url: URL to send request.
        :type url: str
        :param params: Params for request.
        :type params: dict | None
        :return: Response from URL with specified params
        :rtype: Response | None
        """
        self._respect_rate_limit()
        r = requests.Request("GET", url, params=params)
        prepared = self.session.prepare_request(r)

        self.logger.info(f"Запрос к {prepared.url}.")

        try:
            response = self.session.send(prepared, timeout=3)
            response.raise_for_status()
            return response
        except Exception as e:
            self.logger.warning(f"Не удалось установить соединение.")
            self.logger.exception(e)
            return None

    def _respect_rate_limit(self) -> None:
        """
        Waits time if needed to respect requests rate limit.
        """
        now = datetime.datetime.now()
        if self.last_request:
            delta = (now - self.last_request).total_seconds()
            wait_time = self.REQUESTS_DELAY - delta
            if wait_time > 0:
                self.logger.info(f"Ожидание {wait_time:.2f} секунд...")
                time.sleep(self.REQUESTS_DELAY - delta)

        self.last_request = datetime.datetime.now()
