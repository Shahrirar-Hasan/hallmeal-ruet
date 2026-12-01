"""Pattern 1 (Creational): Factory Method - builds the right Meal for a type."""
from .errors import ValidationError


class Meal:
    meal_type = "meal"
    default_price = 0.0

    def __init__(self, item, day, price=None):
        self.item = item
        self.day = day
        self.price = self.default_price if price is None else float(price)


class Breakfast(Meal):
    meal_type, default_price = "breakfast", 20.0


class Lunch(Meal):
    meal_type, default_price = "lunch", 45.0


class Dinner(Meal):
    meal_type, default_price = "dinner", 45.0


class MealFactory:
    _types = {"breakfast": Breakfast, "lunch": Lunch, "dinner": Dinner}

    @classmethod
    def create(cls, meal_type, item, day, price=None):
        kind = cls._types.get(str(meal_type).lower())
        if kind is None:
            raise ValidationError(f"unknown meal type: {meal_type}")
        if not item or not str(item).strip():
            raise ValidationError("item name is required")
        meal = kind(str(item).strip(), day, price)
        if meal.price < 0:
            raise ValidationError("price cannot be negative")
        return meal
