import pytest

from dragon_clinic.dosage import calculate_dose_mg


@pytest.mark.parametrize(
    "weight_kg",
    [pytest.param(100, id="below-cap"), pytest.param(5000, id="capped-at-max")],
)
def test_dose_is_always_float(weight_kg):
    # 4000 == 4000.0, тому порівняння через == тип не перевіряє
    assert type(calculate_dose_mg("fire", weight_kg, 120)) is float
