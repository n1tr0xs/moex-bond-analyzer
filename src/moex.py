from typing import Any

from networker import NetWorker
from schemas import *
import utils


class MOEX_API(NetWorker):
    BOARDGROUPS = [7, 58, 105]

    def __init__(self):
        """
        Inits MOEX_API.
        """
        super().__init__()
        self.session.verify = utils.resource_path("certs\\russian_trusted_root_ca_pem.crt")
        self.REQUESTS_DELAY = round(1 / 3, 1)

    def get_bonds(self) -> list[Bond]:
        """
        Returns all bonds from all boardgroups specified in `MOEX_API.BOARDGROUPS`.
        """
        bonds = []
        for b in self.BOARDGROUPS:
            bonds.extend(self.get_boardgroup_bonds(b))
        return bonds

    def get_boardgroup_bonds(self, boardgroup: str) -> list[Bond]:
        """
        Parse bonds from specified boardgroup.

        :param boardgroup: Boargroup id to parse.
        :type boardgroup: str
        :return: List of bonds found in specified boardgroup.
        :rtype: list[Bond]
        """
        self.logger.info(f"Запрос данных для группы {boardgroup}.")
        bonds = []
        securities = self.fetch_boardgroup_securities(boardgroup)
        self.logger.info(f"В группе {boardgroup} обнаружено {len(securities)} бумаг.")
        for i, ISIN in enumerate(securities, start=1):
            self.logger.info(f"Обработка облигации {ISIN} ({i}/{len(securities)}).")

            bond_data = securities[ISIN]
            try:
                bonds.append(Bond.from_list(bond_data))
            except Exception as e:
                self.logger.warning(
                    f"Ошибка при получении информации по {ISIN}. Информация по облигации: {bond_data}."
                )
                self.logger.exception(e)

        return bonds

    def fetch_boardgroup_securities(self, boardgroup: str) -> dict:
        """
        Returns dictionary of securities found on specified boardgroup.
        Format of dictionary: ISIN -> security_data

        :param boardgroup: Boargroup id to parse.
        :type boardgroup: str
        :return: Dictionary of securities found on specified boardgroup. {ISIN: security_data}
        :rtype: dict
        """
        url = f"https://iss.moex.com/iss/engines/stock/markets/bonds/boardgroups/{boardgroup}/securities.json"
        params = {
            "iss.dp": "comma",
            "iss.meta": "off",
            "iss.only": "securities",
            "securities.columns": "SECID,BONDTYPE,BONDSUBTYPE,COUPON_DETAILS,FACEVALUE_TYPE,SHORTNAME,FACEVALUE,COUPONVALUE,COUPONPERIOD,MATDATE,PREVLEGALCLOSEPRICE,ACCRUEDINT,FACEUNIT,",
        }
        json = self._get_json(url, params=params)
        securities = json.get("securities", {}).get("data", {})
        return {item[0]: item for item in securities}

    def check_bond_qual(self, ISIN: str) -> Any:
        """
        Returns qualification requirements for given bond.

        :param ISIN: ISIN of bond.
        :type ISIN: str
        :param default: Default value for 'not found' qualification requirements.
        :type default: Any
        """
        url = f"https://iss.moex.com/iss/securities/{ISIN}.json"
        params = {
            "iss.dp": "comma",
            "iss.meta": "off",
        }
        json = self._get_json(url, params=params)
        try:
            data = json.get("description", {}).get("data", [])
            for row in data:
                if row[0] == "ISQUALIFIEDINVESTORS":
                    is_qual = bool(int(row[2]))
                    return is_qual
        except Exception as e:
            self.logger.warning(f"Не удалось получить данные по требованиям к квалификации {ISIN}.")
            self.logger.exception(e)


if __name__ == "__main__":
    print("This is module. Import it.")
    input()
