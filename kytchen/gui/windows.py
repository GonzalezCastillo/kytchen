from __future__ import annotations
from typing import TYPE_CHECKING, Callable, Optional, Union

if TYPE_CHECKING:
    from ..mealplan import Mealplan
    from ..recipe import Recipe
    from .widgets import DetailView


_windows: dict[Union[Recipe, Mealplan], DetailView] = {}


def find_window(item: Union[Recipe, Mealplan]) -> Optional[DetailView]:
    return _windows.get(item)


def open_window(
    item: Union[Recipe, Mealplan], new_window: Callable[[], DetailView]
) -> None:
    if item not in _windows:
        _windows[item] = new_window()
    _windows[item].open()


def close_window(item: Union[Recipe, Mealplan]) -> None:
    window = _windows.pop(item, None)
    if window is not None:
        window.deleteLater()
