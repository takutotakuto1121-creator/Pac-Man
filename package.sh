#!/bin/sh
set -e

.venv/bin/pip3 install -q pyinstaller
.venv/bin/pyinstaller --noconfirm --windowed --specpath build --name Pac-Man pac-man.py
cp -r assets config.json INSTRUCTIONS.txt dist/Pac-Man/
tar -czf dist/Pac-Man-linux.tar.gz -C dist Pac-Man
