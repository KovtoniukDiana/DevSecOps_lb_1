import pytest

from dragon_clinic.validation import validate_age, validate_species, validate_weight

KNOWN = ("fire", "ice")


@pytest.mark.parametrize("species", KNOWN)
def test_known_species_is_accepted(species):
    assert validate_species(species, KNOWN) is None


def test_unknown_species_message_is_exact():
    with pytest.raises(ValueError) as err:
        validate_species("earth", KNOWN)
    assert str(err.value) == "Невідомий вид дракона: 'earth'"


@pytest.mark.parametrize("weight_kg", [10, 5000], ids=["min-weight-10", "max-weight-5000"])
def test_boundary_weight_is_accepted(weight_kg):
    assert validate_weight(weight_kg) is None


@pytest.mark.parametrize(
    "weight_kg, message",
    [
        pytest.param(9.99, "Вага 9.99 кг поза допустимим діапазоном 10–5000 кг",
                     id="below-min"),
        pytest.param(5000.01, "Вага 5000.01 кг поза допустимим діапазоном 10–5000 кг",
                     id="above-max"),
        pytest.param(float("nan"), "Вага nan кг поза допустимим діапазоном 10–5000 кг",
                     id="nan"),
    ],
)
def test_weight_message_is_exact(weight_kg, message):
    with pytest.raises(ValueError) as err:
        validate_weight(weight_kg)
    assert str(err.value) == message


def test_zero_age_is_accepted():
    assert validate_age(0) is None


def test_negative_age_message_is_exact():
    with pytest.raises(ValueError) as err:
        validate_age(-1)
    assert str(err.value) == "Вік не може бути від'ємним: -1 міс."
