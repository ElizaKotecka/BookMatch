"""Testy obiektu wartości DailySwipeQuota (dzienny limit decyzji)."""

from datetime import date

import pytest

from services.recommendations.domain.value_objects import DailySwipeQuota

TODAY = date(2027, 1, 10)


def test_register_decision_when_below_limit_returns_new_quota_with_used_plus_one():
    # Arrange
    quota = DailySwipeQuota(day=TODAY, used=3, limit=20)

    # Act
    new_quota = quota.register_decision()

    # Assert
    assert new_quota.used == 4
    assert quota.used == 3  # stary obiekt się nie zmienia


@pytest.mark.parametrize(
    "used, limit",
    [
        (-1, 20),  # ujemne użycie
        (0, 0),  # limit musi być dodatni
        (21, 20),  # użyto więcej niż limit
    ],
)
def test_create_quota_with_invalid_values_throws_value_error(used, limit):
    # Act / Assert
    with pytest.raises(ValueError):
        DailySwipeQuota(day=TODAY, used=used, limit=limit)
