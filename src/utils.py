import logging
import sys
from pathlib import Path
from schemas import Bond, SearchCriteria


logger = logging.getLogger("Utils")


def hide_splash_screen() -> None:
    """
    Hides splash screen on runtime.
    """
    if getattr(sys, 'frozen', False):
        import pyi_splash
        pyi_splash.close()


def resource_path(relative_path: str) -> str:
    """
    Return the absolute path to a resource file.

    Supports both regular Python execution and applications bundled
    with PyInstaller.

    :param relative_path: Path to the resource relative to the project root.
    :type relative_path: str
    :return: Absolute path to the requested resource.
    :rtype: str
    """
    if getattr(sys, 'frozen', False):
        # Run from PyInstaller
        base_path = Path(sys._MEIPASS)
    else:
        # Run from source
        base_path = Path(__file__).resolve().parent.parent

    return str(base_path / relative_path)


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
