import logging

from schemas import Bond, SearchCriteria


logger = logging.getLogger("Utils")


def filter_bonds(bonds: list[Bond], criteria: SearchCriteria) -> list[Bond]:
    """
    Filters given bonds by specified criteria.

    :param bonds: List of bond to filter.
    :type bonds: list[Bond]
    :param criteria: Criterias for filtering.
    :type criteria: SearchCriteria
    :return: List of bonds filtered by specidifed criteria.
    :rtype: list[Bond]
    """
    filtered_bonds = []
    for i, bond in enumerate(bonds, start=1):
        if not (criteria.min_days_to_maturity <= bond.days_to_maturity):
            logger.info(f"Облигация {bond.ISIN} не прошла проверку по сроку погашения ({i}/{len(bonds)}).")
            continue
        if not (bond.days_to_maturity <= criteria.max_days_to_maturity):
            logger.info(f"Облигация {bond.ISIN} не прошла проверку по сроку погашения ({i}/{len(bonds)}).")
            continue
        if not (criteria.min_bond_yield < bond.approximate_yield):
            logger.info(f"Облигация {bond.ISIN} не прошла проверку по линейной доходности ({i}/{len(bonds)}).")
            continue
        if not (criteria.min_bond_xirr < bond.xirr_yield):
            logger.info(f"Облигация {bond.ISIN} не прошла проверку по амортизационной доходности ({i}/{len(bonds)}).")
            continue
        if not (criteria.face_units is None or bond.face_unit in criteria.face_units):
            logger.info(f"Облигация {bond.ISIN} не прошла проверку по валюте ({i}/{len(bonds)}).")
            continue

        logger.info(f"Облигация {bond.ISIN} прошла проверку критериев ({i}/{len(bonds)}).")
        filtered_bonds.append(bond)
    return filtered_bonds
