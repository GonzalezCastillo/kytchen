#!/bin/sh
set -e
cd "$(dirname "$0")"

pyinstaller --noconfirm --clean --windowed \
    --name Kytchen \
    --osx-bundle-identifier ink.sgc.kytchen \
    --icon=kytchen/gui/kytchen.png \
    --add-data="kytchen/gui/kytchen.png:kytchen/gui" \
    --paths . \
    kytchen/gui/__main__.py

