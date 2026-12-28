from __future__ import annotations
from typing import TYPE_CHECKING, Any, Optional, Union

if TYPE_CHECKING:
    from .cookbook import Cookbook
    from .ingredient import Ingredient
    from .mealplan import Mealplan

import uuid
from decimal import Decimal

from .numeric import num, num_string, json_number, metric_strings, Numeric


class Recipe:
    unit = "serv"

    def __init__(
        self,
        cookbook: Cookbook,
        name: str = "",
        category: str = "",
        steps: Optional[list[str]] = None,
        id_name: Optional[str] = None,
    ) -> None:
        self.name = name
        if steps == None:
            steps = []
        self.steps = steps
        self.category = category

        self.cookbook = cookbook
        self.amounts: list[list[Any]] = []
        self._id = id_name if id_name is not None else str(uuid.uuid4())
        self._used: dict[Union[Recipe, Mealplan], int] = {}

    def export(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "name": self.name,
            "category": self.category,
            "id": self._id,
        }
        amounts = []
        for component, amount in self.amounts:
            amounts.append([component._id, str(amount)])

        data["steps"] = list(self.steps)
        data["amounts"] = amounts

        return data

    @classmethod
    def load_steps(cls, data: dict[str, Any], cookbook: Cookbook) -> Recipe:
        id_name = data["id"]
        name = data["name"]
        category = data["category"]
        steps = data["steps"]
        if not all(isinstance(step, str) for step in steps):
            raise ValueError("invalid step")
        return cls(cookbook, name, category, list(steps), id_name)

    def load_amounts(self, data: dict[str, Any]) -> None:
        for entry in data["amounts"]:
            self.new_component(entry[0], entry[1], True)

    def change_amounts(
        self,
        index: int,
        component: Optional[str] = None,
        amount: Optional[Numeric] = None,
        strict: bool = False,
    ) -> bool:
        return self.cookbook.change_entry(
            self, self.amounts, index, component, amount, strict
        )

    def new_component(
        self, id_name: str, amount: Numeric = Decimal(0), strict: bool = False
    ) -> bool:
        return self.cookbook.add_entry(self, self.amounts, id_name, amount, strict)

    def get_amounts(
        self, servings: Numeric = 1
    ) -> list[tuple[Union[Ingredient, Recipe], Decimal]]:
        servings = num(servings)
        amounts = []
        for component, amount in self.amounts:
            amounts.append((component, amount * servings))
        return amounts

    def get_metric(self, metric: str, servings: Numeric = 1) -> Decimal:
        total = Decimal(0)
        amounts = self.get_amounts(servings)
        for component, amount in amounts:
            total += amount * component.get_metric(metric)
        return total

    def get_metrics(self, servings: Numeric = 1) -> dict[str, Decimal]:
        return {
            metric: self.get_metric(metric, servings)
            for metric in self.cookbook.metrics
        }

    def display_name(self) -> str:
        return self.name if self.name else "Untitled recipe"

    def choice_label(self) -> str:
        return f"{self.display_name()} (recipe)"

    def card(self, servings: Numeric = 1) -> dict[str, Any]:
        ingredients = []
        for component, amount in self.get_amounts(servings):
            entry: dict[str, Any] = {
                "name": component.display_name(),
                "amount": json_number(amount),
                "unit": component.unit,
            }
            if isinstance(component, Recipe):
                entry["recipe"] = component.card(amount)
            ingredients.append(entry)
        return {
            "name": self.display_name(),
            "category": self.category,
            "servings": json_number(num(servings)),
            "metrics": {
                metric: json_number(value)
                for metric, value in self.get_metrics(servings).items()
            },
            "metrics_per_serving": {
                metric: json_number(value)
                for metric, value in self.get_metrics().items()
            },
            "ingredients": ingredients,
            "steps": list(self.steps),
        }

    def __repr__(self) -> str:
        metrics = metric_strings(self.get_metrics(), "/serv")
        if not metrics:
            return self.name
        return f"{self.name} ({', '.join(metrics)})"

    def _col(self, col: int, metrics: list[str]) -> Optional[str]:
        if col == 0:
            return self.name
        elif col == 1:
            return self.category
        elif col < 2 + len(metrics):
            return num_string(self.get_metric(metrics[col - 2]))
        else:
            return None

    def get_ingredients(self, servings: Numeric) -> dict[Ingredient, Decimal]:
        servings = num(servings)
        total: dict[Ingredient, Decimal] = {}
        for component, amount in self.amounts:
            add = component.get_ingredients(amount * servings)
            for c, a in add.items():
                if c in total:
                    total[c] += a
                else:
                    total[c] = a
        return total
