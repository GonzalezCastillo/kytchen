from __future__ import annotations
from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from .cookbook import Cookbook
    from .ingredient import Ingredient

from decimal import Decimal

from .numeric import num_string, amount_string, metric_strings, Numeric


class Mealplan:
    def __init__(self, cookbook: Cookbook, name: str = "") -> None:
        self.name = name
        self.cookbook = cookbook
        self._days: list[list[list[Any]]] = []

    def export(self) -> dict[str, Any]:
        data: dict[str, Any] = {"name": self.name}
        days = []
        for day in self._days:
            days.append([[e[0]._id, str(e[1])] for e in day])
        data["days"] = days
        return data

    @classmethod
    def load(cls, data: dict[str, Any], cookbook: Cookbook) -> Mealplan:
        self = cls(cookbook, data["name"])
        for day in data["days"]:
            new_day: list[list[Any]] = []
            for entry in day:
                cookbook.add_entry(self, new_day, entry[0], entry[1], strict=True)
            self._days.append(new_day)
        return self

    def new_day(self) -> None:
        self._days.append([])

    def new_component(
        self, day: int, id_name: str, amount: Numeric = Decimal(0), strict: bool = False
    ) -> bool:
        return self.cookbook.add_entry(self, self._days[day], id_name, amount, strict)

    def display_name(self) -> str:
        return self.name if self.name else "Untitled meal plan"

    def get_ingredients(self) -> dict[Ingredient, Decimal]:
        total: dict[Ingredient, Decimal] = {}
        for day in self._days:
            for component, amount in day:
                for ingredient, value in component.get_ingredients(amount).items():
                    total[ingredient] = total.get(ingredient, Decimal(0)) + value
        return {ingredient: value for ingredient, value in total.items() if value != 0}

    def remove_day(self, day: int) -> None:
        for component, _ in self._days.pop(day):
            self.cookbook.unlink_component(self, component)

    def move_day(self, day: int, offset: int) -> bool:
        target = day + offset
        if not (0 <= day < len(self._days) and 0 <= target < len(self._days)):
            return False
        self._days[day], self._days[target] = self._days[target], self._days[day]
        return True

    def get_shopping_list(self) -> list[list[str]]:
        ls = []
        for component, amount in self.get_ingredients().items():
            ls.append(
                [
                    component.display_name(),
                    amount_string(num_string(amount), component.unit),
                ]
            )
        ls.sort(key=lambda entry: entry[0].lower())
        return ls

    def get_metric(
        self, metric: str, ingredients: Optional[dict[Ingredient, Decimal]] = None
    ) -> Decimal:
        if len(self._days) == 0:
            return Decimal(0)
        if ingredients is None:
            ingredients = self.get_ingredients()
        total = sum(
            (
                element.get_metric(metric) * amount
                for element, amount in ingredients.items()
            ),
            Decimal(0),
        )
        return total / len(self._days)

    def get_metrics(self) -> dict[str, Decimal]:
        ingredients = self.get_ingredients()
        return {
            metric: self.get_metric(metric, ingredients)
            for metric in self.cookbook.metrics
        }

    def get_day_metrics(self, day: int) -> dict[str, Decimal]:
        return {
            metric: sum(
                (
                    component.get_metric(metric) * amount
                    for component, amount in self._days[day]
                ),
                Decimal(0),
            )
            for metric in self.cookbook.metrics
        }

    def __str__(self) -> str:
        string = self.display_name()
        string += "\n\n"
        for i, day in enumerate(self._days):
            string += f"DAY {i + 1}\n"
            for item, amount in day:
                string += f"- {item.display_name()} ({amount_string(str(amount), item.unit)})\n"
            string += "\n"
        string += f"Daily average: {', '.join(metric_strings(self.get_metrics()))}\n"
        return string

    def __repr__(self) -> str:
        return self.name

    def _clear(self) -> None:
        for i in range(len(self._days)):
            self.remove_day(0)

    def _col(self, col: int, metrics: list[str]) -> Optional[str]:
        if col == 0:
            return self.name
        elif col <= len(metrics):
            return num_string(self.get_metric(metrics[col - 1]))
        else:
            return None
