# OHT Scheduler

OHT (Overhead Hoist Transport) Dispatching Scheduler with OCR support. 
This tool provides a graphical interface to calculate and compare EDD (Earliest Due Date) and SPT (Shortest Processing Time) scheduling algorithms for OHT vehicles.

## Features
- **OCR Integration**: Scan tables from images (supports extremely thin fonts and complex Chinese layouts).
- **Manual Input & Excel Support**: Import tasks from Excel, TXT, or paste them manually.
- **Dynamic OHT Count**: Simulate the scheduling results with any number of OHT vehicles.
- **Export to Excel**: Export the calculated scheduling results directly to `.xlsx`.

## Installation
1. Install Python 3.8+
2. Install [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) and ensure the `chi_tra` (Traditional Chinese) language pack is installed.
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
Run the main interface:
```bash
python main.py
```
