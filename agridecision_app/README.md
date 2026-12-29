# AgriDecision AI — local development starter

## Install in your existing project (Windows)

Extract the ZIP into `C:\Users\shrey\agridecision-ai` so the result is `C:\Users\shrey\agridecision-ai\agridecision_app`. Do not replace your existing notebook, original CSV, or `data/processed` folder. Python 3.10+ is recommended. The application is self-contained and only uses local resources.

Open the VS Code terminal (PowerShell):

```powershell
cd C:\Users\shrey\agridecision-ai\agridecision_app
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in your browser. Use Ctrl+C to stop the server. Do not open `index.html` directly: it needs the local API. For API docs use `http://127.0.0.1:8000/docs`.

## Project layout

```
agridecision-ai/
  data/processed/maharashtra_yield_audited.csv  # your existing audit output
  model/yeild model/                          # existing notebook, unchanged
  agridecision_app/                           # extract the folder agridecision_app (name has no spaces)
    app.py                                   # FastAPI backend
    frontend/
      index.html                             # web interface
      styles.css
      app.js                                 # interface and API integration
      catalog.json                           # historical categories from your source CSV
    models/
      __init__.py
      yield_model.py                         # UNTRAINED model architecture and data policy
      train.py                               # run manually later
    artifacts/
      README.md                              # trained joblib and metrics will appear here
    tests/test_app.py
    requirements.txt
```

## Train later, not now

No real model or fabricated predictions is shipped. When your reviewed data is ready, open a second terminal in `agridecision_app`:

```powershell
.\.venv\Scripts\python.exe -m models.train --data ..\data\processed\maharashtra_yield_audited.csv --profile baseline
```

The default creates `artifacts/yield_model.joblib` and `artifacts/yield_model.metrics.json`. The frontend automatically detects them on reload. Only load trusted, locally generated joblib files. Review the evaluation before using any forecasts. The trained pipeline includes preprocessing, so do not manually one-hot encode the input.

### Baseline policy

- Predict district-level yield in tonnes/hectare, conditional on positive production by default. The model uses District, Crop, Season and Start_Year only. Production, Area, Yield and review flags are not predictors. Area entered in the frontend is used only to scale the forecast into total production and revenue.
- Require the audited anomaly flag columns. Exclude Cotton (Bales), nonpositive area, missing production, nonfinite data, inconsistent production/yield arithmetic and the nine flagged Maize/Sesamum/Rice anomalies provisionally. No rows are removed from the saved audited file. Existing positive candidate count is 16,917; if exactly the nine flagged records are present and no other checks fail, expected baseline count is 16,908. A run on real data has not been performed.
- Explicit zero production rows are excluded by default. This means results do not estimate failure risk or unconditional expected yield. Only enable `--include-verified-zero-yields` once the explicit zero observations have been verified. Never treat missing production as zero. The flag is global: do not use it if only some zeros are verified; prepare a reviewed dataset first.
- Use chronological holdout (last three distinct agricultural years by default), compare a fixed Random Forest with a historical district/crop/season median. Report MAE, RMSE, R² and per-crop metrics; evaluate only combinations meeting coverage thresholds. Report test coverage as well. No hyperparameter selection or accuracy claim. Then refit the fixed pipeline on all eligible historical data; the generated artifact is a prototype, not approved for operational use.
- Require at least three distinct historical years for a crop and two for its district/crop/season combination. These are provisional engineering thresholds, not guarantees of statistical reliability. Sparse categories may be unavailable. Only forecast years after training; tree ensembles do not reliably extrapolate trends. Historical district names are preserved. Catalog comes from historical source, not an agronomic crop suitability list; update it when new supported regions/crops are added.

### Enriched profile after more data collection

The same training script also supports `--profile enriched` when the reviewed joined CSV contains **all** baseline columns plus:

| Column | Definition / required units |
|---|---|
| Soil_pH | Representative pre-season soil pH, 0–14 |
| Nitrogen_kg_ha | Soil-test nitrogen, kg/ha |
| Phosphorus_kg_ha | Soil-test phosphorus, kg/ha |
| Potassium_kg_ha | Soil-test potassium, kg/ha |
| Season_Rainfall_Forecast_mm | Seasonal total forecast as known before planting, mm |
| Season_Temperature_Forecast_C | Seasonal mean forecast as known before planting, °C |
| Irrigation_Available | Pre-season irrigation availability, binary 0/1 |

The model rejects missing or out-of-range enriched features rather than fabricating them. Use a consistent soil-test protocol (including nutrient basis), observation dates, forecast issuance dates, season definitions and district boundary identifiers. Do not use realized in-season weather as a stand-in for pre-season forecasts; enforce as-of joins. Match feature spatial scale to the target: district aggregate yield cannot validate farm-specific soil responses. Collect farm-level yields and inputs for a later farmer-specific model. No current live API is integrated. ENSO, logistics, market-price forecasting, rotations, risk and crop suitability are future modules, not implemented prediction features.

```powershell
.\.venv\Scripts\python.exe -m models.train --data ..\data\processed\maharashtra_yield_enriched.csv --profile enriched
```

The enriched model replaces the local baseline artifact; retain an archived copy if you want to compare. The frontend requires environmental inputs once it detects an enriched artifact. Economic estimates are manual scenarios: production (tonnes) × 10 × price per quintal − area (ha) × cost per hectare. The UI only ranks estimated net returns if every selected crop has a supported prediction and complete price/cost inputs. This is not a risk-adjusted recommendation. No scenario inputs are persisted by the app.

## Smoke tests

```powershell
.\.venv\Scripts\python.exe -m pip install pytest httpx
.\.venv\Scripts\python.exe -m pytest -q
```

Tests create small synthetic models in temporary directories, not deployment artifacts. Run locally before development. This app is for local development only (no authentication or production deployment controls).
