from __future__ import annotations
from typing import Any, Optional, cast

from PyQt6.QtWidgets import QWidget

from ..cookbook import Cookbook
from ..ingredient import Ingredient
from ..numeric import num
from .widgets import ask_name, confirm_delete_component
from .tables import SortTableModel, SortTable


class IngredientModel(SortTableModel):
    content: list[Ingredient]
    placeholders = {0: "Unnamed ingredient"}

    def __init__(self, parent: Optional[QWidget], cookbook: Cookbook) -> None:
        self.cookbook = cookbook
        self.header_names = (
            ["Ingredient"]
            + [f"{metric}/unit" for metric in cookbook.metrics]
            + ["Unit"]
        )
        self.align = ["left"] + ["right"] * len(cookbook.metrics) + ["center"]
        super().__init__(parent, cookbook.ingredients)

    def get_data(self, row: int, col: int) -> Optional[str]:
        ing = self.content[row]
        return ing._col(col, self.cookbook.metrics)

    def set_data(self, row: int, col: int, value: Any) -> bool:
        ing = self.content[row]
        metrics = self.cookbook.metrics
        if col == 0:
            ing.name = value
        elif col < 1 + len(metrics):
            try:
                value = num(value)
            except:
                return False
            ing.metrics[metrics[col - 1]] = value
        elif col == 1 + len(metrics):
            ing.unit = value

        return True

    def new_entry(self) -> None:
        name = ask_name(cast(Optional[QWidget], self.parent()), "ingredient")
        if name is not None:
            self.cookbook.register_ingredient(Ingredient(name))

    def delete_entry(self, row: int) -> None:
        if confirm_delete_component(
            cast(Optional[QWidget], self.parent()), "ingredient", self.content[row]
        ):
            self.cookbook.delete_ingredient(row)


class IngredientTable(SortTable):
    ModelClass = IngredientModel
    item_name = "ingredient"
    stretch_widths = [0]

    def __init__(self, cookbook: Cookbook) -> None:
        super().__init__(cookbook)
        self.resize_columns(
            [(self.model.ncols - 1, 100)], [], [], list(range(1, self.model.ncols - 1))
        )
