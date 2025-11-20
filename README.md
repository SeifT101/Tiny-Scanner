# Lexical Scanner - Source Code

A lexical scanner/tokenizer for a simple programming language.

## Files
- `scanner.py` - Core scanner module with command-line interface
- `scanner_gui.py` - GUI application for the scanner
- `input.txt` - Sample input file

## Usage

### Command Line
```bash
python scanner.py input.txt
```

### GUI Application
```bash
python scanner_gui.py
```

The GUI allows you to:
- Load input files or type/edit text directly
- Scan and view tokens in a side-by-side layout
- Save results to file

## Requirements
- Python 3.x
- tkinter (included with Python)

## Building Executables

To create standalone .exe files using PyInstaller:

1. Install PyInstaller:
```bash
pip install pyinstaller
```

2. Build the executables:
```bash
pyinstaller --onefile --noconfirm --clean --name scanner scanner.py
pyinstaller --onefile --noconfirm --clean --windowed --name scanner_gui scanner_gui.py
```

**Build flags explained:**
- `--onefile` - Bundles everything into a single executable file
- `--noconfirm` - Automatically overwrites existing output without confirmation
- `--clean` - Cleans PyInstaller cache before building (ensures fresh build)
- `--windowed` - Hides the console window (for GUI applications)
- `--name` - Sets the output executable name

The .exe files will be created in the `dist/` folder.
