from __future__ import annotations
from typing import Any, Optional, cast

import json
from decimal import Decimal
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QHeaderView,
    QFileDialog,
)

from ..cookbook import Cookbook
from ..numeric import exact_string
from ..recipe import Recipe
from .widgets import (
    DetailView,
    ServingsBox,
    ask_name,
    confirm_delete_component,
    show_error,
    no_margin,
)
from .windows import find_window, close_window
from .delegates import TextDelegate
from .tables import (
    DashboardTable,
    DashboardTableModel,
    CoreTableModel,
    FixTable,
    EntriesTable,
)


class RecipeDashModel(DashboardTableModel):
    content: list[Recipe]
    placeholders = {0: "Untitled recipe"}

    def __init__(self, parent: Optional[QWidget], cookbook: Cookbook) -> None:
        self.cookbook = cookbook
        self.header_names = (
            ["Recipe name", "Category"]
            + [f"{metric}/serv" for metric in cookbook.metrics]
            + [""]
        )
        self.align = ["left", "left"] + ["right"] * len(cookbook.metrics)
        self.not_editable = list(range(2, len(self.header_names)))
        super().__init__(parent, cookbook.recipes)

    def get_data(self, row: int, col: int) -> Optional[str]:
        recipe = self.content[row]
        return recipe._col(col, self.cookbook.metrics)

    def set_data(self, row: int, col: int, value: Any) -> bool:
        recipe = self.content[row]
        if col == 0:
            recipe.name = value
            window = find_window(recipe)
            if window is not None:
                window.refresh_name()
        elif col == 1:
            recipe.category = value

        return True

    def new_entry(self) -> None:
        name = ask_name(cast(Optional[QWidget], self.parent()), "recipe")
        if name is not None:
            self.cookbook.register_recipe(Recipe(self.cookbook, name))

    def delete_entry(self, row: int) -> None:
        recipe = self.content[row]
        if confirm_delete_component(
            cast(Optional[QWidget], self.parent()), "recipe", recipe
        ):
            self.cookbook.delete_recipe(row)
            close_window(recipe)

    def new_window(self, row: int, parent: Optional[QWidget]) -> DetailView:
        return RecipeView(self.content[row], parent)


class RecipeDashTable(DashboardTable):
    ModelClass = RecipeDashModel
    item_name = "recipe"
    default_widths = [(1, 120)]
    stretch_widths = [0]

    def __init__(self, cookbook: Cookbook) -> None:
        super().__init__(cookbook)
        self.resize_columns([], [], [], list(range(2, self.model.ncols - 1)))


class RecipeView(DetailView):
    metric_suffix = "/serv"

    def __init__(self, recipe: Recipe, parent: Optional[QWidget]) -> None:
        super().__init__(recipe, parent, 600, 760)
        self.recipe = recipe

        self.servings_box = ServingsBox()
        self.servings_box.valueChanged.connect(lambda: self.update_servings())
        self.servings_row = QWidget()
        servings_layout = QHBoxLayout(self.servings_row)
        no_margin(servings_layout)
        servings_layout.addWidget(QLabel("Servings"))
        servings_layout.addWidget(self.servings_box)
        servings_layout.addStretch()
        self.body.addWidget(self.servings_row)

        self.amounts_table = AmountsTable(recipe, recipe.amounts)
        self.amounts_table.model.refresh.connect(self.refresh)
        self.amounts_table.model.modelReset.connect(self.refresh)
        self.body.addWidget(self.amounts_table)

        self.steps_table = StepsTable(recipe.steps)
        self.body.addWidget(self.steps_table)

        self.save_button = QPushButton("Save…")
        self.save_button.clicked.connect(self.save_card)
        self.controls.insertWidget(1, self.save_button)

        self.set_editing(False)
        self.refresh()

    def set_editing(self, edit: bool) -> None:
        super().set_editing(edit)
        self.steps_table.set_editable(edit)
        self.amounts_table.set_editable(edit)
        self.servings_row.setVisible(not edit)
        self.save_button.setVisible(not edit)
        self.update_servings()

    def refresh(self) -> None:
        super().refresh()
        self.amounts_table.model.update_metrics()

    def update_servings(self) -> None:
        self.amounts_table.model.set_servings(
            Decimal(1) if self.editing else self.servings_box.servings()
        )

    def save_card(self) -> None:
        servings = self.servings_box.servings()
        plural = "serving" if servings == 1 else "servings"
        name = f"{self.recipe.display_name()} ({exact_string(servings)} {plural}).json"
        name = name.replace("/", "-")
        folder = (
            Path(self.recipe.cookbook.path).parent
            if self.recipe.cookbook.path
            else Path.home()
        )
        path, _ = QFileDialog.getSaveFileName(
            self, "Save recipe", str(folder / name), "JSON (*.json)"
        )
        if not path:
            return
        if not path.endswith(".json"):
            path += ".json"
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.recipe.card(servings), f, indent=2, ensure_ascii=False)
        except OSError as error:
            show_error(self, f"Could not save {path}: {error}")


class StepsTableModel(CoreTableModel):
    content: list[str]
    header_names = ["Step"]
    align = ["left"]
    placeholders = {0: "Insert a step…"}

    def get_data(self, row: int, col: int) -> Optional[str]:
        return self.content[row] if col == 0 else None

    def set_data(self, row: int, col: int, value: Any) -> bool:
        if col != 0:
            return False
        self.content[row] = value
        return True

    def new_entry(self) -> None:
        self.content.append("")

    def delete_entry(self, row: int) -> None:
        del self.content[row]


class StepsTable(FixTable):
    model: StepsTableModel
    ModelClass = StepsTableModel
    item_name = "step"
    stretch_widths = [0]

    def __init__(self, steps: list[str]) -> None:
        super().__init__(steps)
        self.table.setWordWrap(True)
        self.table.setItemDelegateForColumn(0, TextDelegate(self.table))
        rows = cast(QHeaderView, self.table.verticalHeader())
        rows.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)


class AmountsTable(EntriesTable):
    item_name = "ingredient"
