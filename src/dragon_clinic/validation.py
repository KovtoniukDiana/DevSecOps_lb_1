"""Валідація вхідних даних для розрахунку дози ліків."""

from collections.abc import Iterable

MIN_WEIGHT_KG = 10      # допустима вага, включно
MAX_WEIGHT_KG = 5000    # допустима вага, включно


def validate_species(species: str, known: Iterable[str]) -> None:
    """Вид дракона має бути серед відомих видів."""
    if species not in known:
        raise ValueError(f"Невідомий вид дракона: {species!r}")


def validate_weight(weight_kg: float) -> None:
    """Вага — від MIN_WEIGHT_KG до MAX_WEIGHT_KG кг включно.

    Умову записано ланцюжком `not a <= x <= b`, а не `x < a or x > b`:
    усі порівняння з NaN хибні, тому наївна форма пропустила б NaN.
    """
    if not MIN_WEIGHT_KG <= weight_kg <= MAX_WEIGHT_KG:
        raise ValueError(
            f"Вага {weight_kg} кг поза допустимим діапазоном "
            f"{MIN_WEIGHT_KG}–{MAX_WEIGHT_KG} кг"
        )


def validate_age(age_months: int) -> None:
    """Вік у місяцях не може бути від'ємним."""
    if age_months < 0:
        raise ValueError(f"Вік не може бути від'ємним: {age_months} міс.")
