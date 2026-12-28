import sys
from importlib.util import find_spec


def main() -> None:
    if find_spec("PyQt6") is None:
        sys.exit(
            "The Kytchen GUI needs PyQt6, which is not installed.\n"
            'You can install it with: pip3 install "kytchen[gui]"'
        )
    from .app import main as run

    run()
