from dataclasses import dataclass
import datetime


@dataclass
class SearchCriteria:
    """
    Search criterias dataclass.

    Args:
        min_bond_yield (float): Minimum bond approximate yield.
        min_days_to_maturity (float): Minimum days to bond maturity.
        max_days_to_maturity (float): Maximum days to bond maturity.
        face_units (list[str]): Allowed face units for bond. Defaults to "SUR". Use None if you don't care about face units.
    """

    min_bond_yield: float = 0
    min_bond_xirr: float = 0
    min_days_to_maturity: float = 1
    max_days_to_maturity: float = float("inf")
    face_units: list[str] | None = ("SUR",)  # Use None if don't care about face unit
    tax: float = 0
    commission: float = 0


class Bond:
    """
    Bond class.
    """

    def __init__(
        self,
        ISIN: str,
        bond_type: str,
        bond_subtype: str,
        coupon_details: str,
        facevalue_type: str,
        name: str,
        face_value: float,
        coupon_value: float,
        coupon_period: int,
        maturity_date: datetime.date,
        price: float,
        ACI: float,
        face_unit: str,
        credit_score: str | None = None,
        is_qual: bool | None = None,
        tax: float = 0,
        commission: float = 0,
    ):
        """
        Initialize Bond.

        :param ISIN: Bond ISIN.
        :type ISIN: str
        :param bond_type: Bond type.
        :type bond_type: str
        :param bond_subtype: Bond SubType.
        :type bond_subtype: str
        :param coupon_details: Coupon details.
        :type coupon_details: str
        :param facevalue_type: Face value type.
        :type facevalue_type: str
        :param name: Bond name.
        :type name: str
        :param face_value: Bond face value. Defaults to 0.
        :type face_value: float
        :param coupon_value: Bond coupons face value. Defaults to 0.
        :type coupon_value: float
        :param coupon_period: Bond coupons period. Defaults to +infinity.
        :type coupon_period: int
        :param maturity_date: Bond maturity date.
        :type maturity_date: datetime.date
        :param price: Bond current price in percents. Defaults to +intfinity.
        :type price: float
        :param ACI: Bond accumalated coupond income for now.
        :type ACI: float
        :param face_unit: Bond face unit.
        :type face_unit: str
        :param credit_score: Bond credit score.
        :type credit_score: str | None
        :param is_qual: Qulified investors only bond.
        :type is_qual: bool | None
        :param tax: Tax value
        :type tax: float
        :param commission: Commissions value
        :type commission: float
        """
        self.ISIN: str = ISIN
        self.bond_type: str = bond_type
        self.bond_subtype: str = bond_subtype
        self.coupon_details: str = coupon_details
        self.facevalue_type: str = facevalue_type
        self.bond_name: str = name
        self.face_value: float = face_value or 0
        self.coupon_value: float = coupon_value or 0
        self.coupon_period: int = coupon_period or float("inf")
        self.maturity_date: datetime.date = maturity_date
        self.bond_price: float = price or float("inf")
        self.ACI: float = ACI
        self.face_unit: str = face_unit
        self.credit_score: str = credit_score
        self.is_qual: bool = is_qual
        self.tax: float = tax
        self.commission: float = commission

    @classmethod
    def from_list(cls, data: list):
        return cls(
            ISIN=data[0],
            bond_type=data[1],
            bond_subtype=data[2],
            coupon_details=data[3],
            facevalue_type=data[4],
            name=data[5],
            face_value=float(data[6]),
            coupon_value=float(data[7]),
            coupon_period=float(data[8]),
            maturity_date=datetime.datetime.strptime(data[9], "%Y-%m-%d").date(),
            price=float(data[10]),
            ACI=float(data[11]),
            face_unit=data[12],
        )

    @classmethod
    def headers(cls):
        return [
            "Наименование",
            "ISIN",
            "Тип облигации",
            "Подтип облигации",
            "Детали купона",
            "Тип номинала",
            "Номинал, вал.",
            "Цена на бирже, %",
            "Цена на бирже с НКД, вал.",
            "Осталось купонов, шт.",
            "Номинал купона, вал.",
            "Дней до погашения, дни",
            "Годовая доходность (линейная), %",
            "Годовая доходность (амортизационная), %",
            "Доход к погашению, %",
            "Валюта",
            "Кредитный рейтинг эмитента",
            "Для квалифицированных инвесторов",
        ]

    @property
    def as_list(self) -> list:
        qual_alias = {
            None: "Неизвестно",
            True: "Да",
            False: "Нет",
        }
        return [
            self.bond_name,
            self.ISIN,
            self.bond_type,
            self.bond_subtype,
            self.coupon_details,
            self.facevalue_type,
            self.face_value,
            self.bond_price,
            self.broker_price,
            self.coupons_amount,
            self.coupon_value,
            self.days_to_maturity,
            self.approximate_yield,
            self.xirr_yield,
            self.yield_to_maturity,
            self.face_unit,
            self.credit_score,
            qual_alias[self.is_qual],
        ]

    @property
    def broker_price(self) -> float:
        """
        Calculates bond price on broker.
        Formula: (face_value * bond_price / 100 + ACI) * (1 + commission)

        :return: Bond price on broker.
        :rtype: float
        """
        price = self.face_value * self.bond_price / 100  # no ACI
        price = price + self.ACI  # current market price
        price *= 1 + self.commission  # including commission
        return price

    @property
    def coupons_amount(self) -> int:
        """
        Calculates amount of coupons left in bond.

        :return: Amount of coupons left in bond.
        :rtype: int
        """
        if not self.coupon_period:
            return 0

        full_coupons, part_coupon = divmod(self.days_to_maturity, self.coupon_period)
        coupons = full_coupons + bool(part_coupon)
        return coupons

    @property
    def days_to_maturity(self) -> int:
        """
        Calculates days to bond maturity date from today.

        :return: Days to bond maturity date from today.
        :rtype: int
        """
        return (self.maturity_date - datetime.date.today()).days

    @property
    def coupons_income(self) -> float:
        """
        Calculates coupons income to maturity date.

        :return: Total coupons income to maturity date.
        :rtype: float
        """
        return self.coupons_amount * self.coupon_value

    @property
    def total_income(self) -> float:
        """
        Calculates total income from bond - `Face value + Coupons income`

        :return: Total bond income.
        :rtype: float
        """
        return (self.face_value + self.coupons_income) * (1 - self.tax / 100)

    @property
    def yield_to_maturity(self) -> float:
        """
        Calculates total yield to maturity as a percentage of the invested amount.

        :return: Total yield in percents from today to maturity relative to broker price.
        :rtype: float
        """
        if self.days_to_maturity <= 0:
            return 0

        total_yield = (self.total_income / self.broker_price - 1) * 100

        return round(total_yield, 2)

    @property
    def approximate_yield(self) -> float:
        """
        Calculates approximate bond yield from today to maturity date in percents.

        :return: Approximate bond yield from today to maturity date in percents.
        :rtype: float
        """
        if self.days_to_maturity <= 0:
            return 0

        return round(self.yield_to_maturity / self.days_to_maturity * 365, 2)

    @property
    def xirr_yield(self) -> float:
        if self.days_to_maturity <= 0:
            return 0

        try:
            xirr = (self.total_income / self.broker_price) ** (365 / self.days_to_maturity) - 1
        except OverflowError:
            return float('inf')
        return round(xirr * 100, 2)
