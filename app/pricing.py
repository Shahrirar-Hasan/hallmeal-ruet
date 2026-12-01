"""Pattern 2 (Behavioral): Strategy - the billing rule depends on student category."""
from abc import ABC, abstractmethod
from .errors import ValidationError


class PricingStrategy(ABC):
    @abstractmethod
    def total(self, prices):
        """Return the bill for a list of meal prices."""


class RegularPricing(PricingStrategy):
    def total(self, prices):
        return round(sum(prices), 2)


class ScholarshipPricing(PricingStrategy):
    """Scholarship students pay half."""
    def total(self, prices):
        return round(sum(prices) * 0.5, 2)


class GuestPricing(PricingStrategy):
    """Guests pay a 10% service charge."""
    def total(self, prices):
        return round(sum(prices) * 1.10, 2)


_STRATEGIES = {"regular": RegularPricing, "scholarship": ScholarshipPricing,
               "guest": GuestPricing}
CATEGORIES = tuple(_STRATEGIES)


def get_strategy(category):
    try:
        return _STRATEGIES[category]()
    except KeyError:
        raise ValidationError(f"unknown category: {category}")
