\# 🌱 AgriDecision AI



\### AI-Powered Pre-Season Crop Recommendation and Agricultural Decision Support System



!\[Python](https://img.shields.io/badge/Python-3776AB?logo=python\&logoColor=white)

!\[Machine Learning](https://img.shields.io/badge/Machine\_Learning-Scikit\_Learn-orange)

!\[FastAPI](https://img.shields.io/badge/FastAPI-009688)

!\[Status](https://img.shields.io/badge/Status-In\_Development-yellow)



\## Overview



AgriDecision AI is an agricultural decision support system

designed to help farmers make informed crop selection

decisions before the sowing season.



The project initially focuses on Maharashtra, India,

with plans to integrate soil health, historical crop yields,

seasonal weather forecasts, market prices, cultivation

costs and agricultural risk factors.



\## Problem Statement



Farmers face multiple uncertainties while selecting crops:



\- Unpredictable rainfall and weather conditions

\- Soil nutrient deficiencies

\- Fluctuating agricultural commodity prices

\- Increasing cultivation costs

\- Limited access to location-specific agricultural insights

\- Uncertainty in expected yield and profitability



AgriDecision AI aims to address these challenges through

data analysis and machine learning.



\## Project Objectives



\- Predict district-level crop yields.

\- Evaluate soil suitability for different crops.

\- Incorporate seasonal weather forecasts.

\- Estimate cultivation costs and expected profitability.

\- Assess agricultural risks.

\- Recommend suitable crops based on farmer constraints.



\## Proposed System Architecture



```mermaid

flowchart TD

&#x20;   A\[Farmer Inputs] --> F\[Data Integration]

&#x20;   B\[Soil Health Data] --> F

&#x20;   C\[Historical Crop Yield] --> F

&#x20;   D\[Weather and Climate Data] --> F

&#x20;   E\[Market Prices and Costs] --> F



&#x20;   F --> G\[Data Preprocessing]

&#x20;   G --> H\[Feature Engineering]

&#x20;   H --> I\[Yield Prediction]

&#x20;   H --> J\[Soil Suitability Analysis]

&#x20;   H --> K\[Risk Assessment]



&#x20;   I --> L\[Decision Engine]

&#x20;   J --> L

&#x20;   K --> L



&#x20;   L --> M\[Crop Recommendation]

&#x20;   L --> N\[Profitability Estimation]

&#x20;   L --> O\[Farmer Dashboard]

```



\## Dataset Analysis



\### 1. Crop Production Dataset



| Parameter | Value |

|-----------|-------|

| Original records | 345,407 |

| Maharashtra records | 17,922 |

| District labels | 36 |

| Crop categories | 30 |

| Historical coverage | 1997-98 to 2019-20 |

| Positive-production tonne-based candidates | 16,917 |



\### 2. Soil Health Card Dataset



| Parameter | Value |

|-----------|-------|

| Maharashtra records | 551,955 |

| Districts | 34 |

| Blocks | 344 |

| Soil parameters | 12 |

| Village-year profiles | 19,032 |

| Years | 2023-24 and 2024-25 |



Soil category shares remain exploratory pending

confirmation of the source column definitions.



\## Exploratory Data Analysis



The following data quality checks have been performed:



\- Missing value analysis

\- Duplicate record detection

\- Crop-wise statistical analysis

\- District-wise yield analysis

\- Historical yield trend analysis

\- IQR-based outlier detection

\- Production unit consistency checks

\- Crop-season distribution analysis

\- Soil nutrient category analysis

\- Yield calculation validation



\### Key Data Quality Findings



| Observation | Records |

|-------------|--------:|

| Missing production | 307 |

| Zero production | 102 |

| Zero yield | 409 |

| Statistical yield outliers | 565 |

| Cotton records measured in bales | 596 |

| Maize anomalies flagged | 6 |

| Sesamum anomalies flagged | 2 |

| Rice anomalies flagged | 1 |



Statistical outliers are flagged for investigation

before any removal or correction.



\## Technology Stack



| Category | Technologies |

|----------|--------------|

| Programming | Python |

| Data Processing | Pandas, NumPy |

| Visualization | Matplotlib, Seaborn |

| Machine Learning | Scikit-learn |

| Backend | FastAPI |

| Frontend | HTML, CSS, JavaScript |

| Development | JupyterLab, VS Code |

| Version Control | Git, GitHub |



\## Machine Learning Approach



\### Yield Prediction



\- Supervised regression

\- Random Forest regression baseline

\- Chronological train-test splitting

\- Historical median benchmark

\- Feature engineering

\- Data leakage prevention



\### Planned Evaluation Metrics



\- Mean Absolute Error (MAE)

\- Root Mean Squared Error (RMSE)

\- R-squared (R²)



Model training and performance evaluation are pending.

No predictive accuracy is claimed at this stage.



\## Project Structure



```text

agridecision-ai/

├── agridecision\_app/

├── api/

├── data/

├── frontend/

├── models/

├── notebooks/

├── src/

├── tests/

├── .gitignore

└── README.md

```



\## Running the Application



From the project root, using Windows PowerShell:



```powershell

python -m venv .venv



.\\.venv\\Scripts\\python.exe -m pip install -r agridecision\_app\\requirements.txt



Set-Location agridecision\_app



..\\.venv\\Scripts\\python.exe -m uvicorn app:app --reload

```



Open the application at:



http://127.0.0.1:8000



API documentation:



http://127.0.0.1:8000/docs



The application requires a trained model artifact

to generate actual yield predictions.



\## Development Roadmap



\- \[x] Project architecture

\- \[x] Initial dataset collection

\- \[x] Crop yield exploratory data analysis

\- \[x] Crop yield data quality auditing

\- \[x] Exploratory soil data preprocessing

\- \[x] Initial frontend implementation

\- \[x] Initial FastAPI backend

\- \[x] Baseline model architecture

\- \[ ] Soil data definition verification

\- \[ ] Updated crop yield data collection

\- \[ ] Historical weather integration

\- \[ ] IMD seasonal forecast integration

\- \[ ] El Niño and La Niña analysis

\- \[ ] Market price integration

\- \[ ] Cultivation cost analysis

\- \[ ] Feature engineering

\- \[ ] Model training and evaluation

\- \[ ] Crop recommendation engine

\- \[ ] Risk and profitability assessment

\- \[ ] Deployment



\## Current Limitations



\- Historical crop yield data currently ends in 2019-20.

\- Available soil data covers 2023-24 and 2024-25.

\- Soil and crop yield datasets currently lack overlapping

&#x20; agricultural years.

\- Live weather and market integrations are pending.

\- The predictive model has not yet been trained.

\- District-level estimates require further validation

&#x20; before farm-level use.



\## Data Availability



Large datasets and trained model artifacts are excluded

from version control.



Dataset sources and preparation instructions will be

documented separately.



\## Author



\*\*Shreyash Deshmukh\*\*



Data Science | Machine Learning | Data Analytics



\## Project Status



🚧 Under active development



This project is intended for research and agricultural

decision-support development. It has not yet been

validated for operational farming decisions.

