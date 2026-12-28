<p align="center">
  <img src="https://raw.githubusercontent.com/GonzalezCastillo/kytchen/master/kytchen/gui/kytchen.png" alt="Kytchen icon" width="96">
</p>

<h1 align="center">Kytchen</h1>

This is a simple Python utility for handling recipes and meal plans. For recipes, Kytchen lets you:

- Design recipes modularly, referencing other recipes and a common collection of ingredients.
- Keep track of the caloric content of every recipe with the information that you provide for each of your ingredients. You can also define your own metrics in each cookbook (protein, fibre, cost...), and Kytchen will keep track of them as well.
- Scale your recipes for different serving sizes.
- Design your recipes interactively in a GUI (or through Python) and save them in a JSON file for future use.

For meal plans, it can:

- Help you efficiently organise and plan your cooking.
- Keep track of your average daily caloric intake, as well as the average of any other metric that you define.
- Generate a shopping list for every meal plan.

<p align="center">
  <img src="https://raw.githubusercontent.com/GonzalezCastillo/kytchen/master/doc/screenshot.png" alt="Screenshot of the Kytchen GUI" width="700">
</p>

## Installation

This package is on PyPI as `kytchen`, and it comes in two flavours:

- `pip3 install "kytchen[gui]"` installs Kytchen with its graphical interface, which you can launch with the `kytchen` command.
- `pip3 install kytchen` installs only the core, which has no dependencies and can be used from Python scripts:

```python
from kytchen import Cookbook

cookbook = Cookbook.load("cookbook.json")
for recipe in cookbook.recipes:
    print(recipe)
```

If you'd rather build a standalone app, clone this repository, run `pip3 install ".[gui]" pyinstaller pillow`, and then run `./build.sh`.

## How to use

The GUI is self-explanatory. For the API, there is a [short tutorial](https://github.com/GonzalezCastillo/kytchen/blob/master/doc/kytchen-tutorial.ipynb).

## What's next?

This is still an alpha version — there are plenty of things yet to be done! Keep in mind that I only work on this project every now and then, so the development process is likely going to be *very* slow.

Nevertheless, I do use this package to handle my own recipes, so I should be quick to fix any bugs!

If you find any bugs yourself or you have any suggestions on how to improve Kytchen, please [get in touch](https://sgc.ink/about)!
