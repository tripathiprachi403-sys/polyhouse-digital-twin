# Polyhouse Digital Twin — Python Prototype

## Requirements
- Python 3.9 or newer
- Internet connection for the first package installation

## Run on Windows (VS Code)
1. Extract this folder.
2. Open the folder in VS Code.
3. Open Terminal → New Terminal.
4. (Optional but recommended) Create a virtual environment:
   `py -m venv .venv`
   `.venv\Scripts\activate`
5. Install packages:
   `py -m pip install -r requirements.txt`
6. Start the app:
   `py -m streamlit run app.py`
7. A browser tab should open at `http://localhost:8501`.

If `py` is not recognized, try `python` instead.

## Features
- Polyhouse dimensions and crop selection
- Outdoor weather and design inputs
- Estimated internal temperature, humidity and airflow index
- 3 × 4 zone temperature heatmap
- Zone humidity table
- Rule-based design recommendations
- Current vs higher-ventilation scenario comparison
- CSV download of zone estimates

## Scientific limitation
This is a hackathon UI + simplified heuristic microclimate model. It is NOT a CFD solver and is not validated for engineering or crop-management decisions. The next development stage should replace the heuristic equations with a documented, calibrated physical model or CFD solver and validate outputs against sensor measurements.
