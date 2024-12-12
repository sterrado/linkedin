#!/bin/bash

# Install PyInstaller
pip install pyinstaller==6.9.0

# Create the executable
pyinstaller --onefile --windowed \
    --hidden-import=selenium \
    --hidden-import=webdriver_manager \
    --hidden-import=dotenv \
    main.py

echo "Build complete. Executable created in the dist folder."