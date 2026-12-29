\# AgriDecision AI – Data Documentation



\## Overview



This directory manages agricultural datasets used for

exploratory data analysis, preprocessing and future

machine learning model development.



Large datasets are excluded from version control.



\## Directory Structure



```text

data/

├── raw/

│   ├── soil/

│   └── crop\_yield/

├── processed/

└── README.md

```



\## 1. Crop Production Dataset



\*\*Dataset:\*\* India Agriculture Crop Production



\*\*File:\*\* India Agriculture Crop Production.csv



\*\*Geographical Scope:\*\* India



\*\*Selected State:\*\* Maharashtra



\*\*Exact download URL:\*\* Pending verification



\### Dataset Summary



| Attribute | Value |

|-----------|-------|

| Original records | 345,407 |

| Maharashtra records | 17,922 |

| Original columns | 10 |

| District labels | 36 |

| Crop categories | 30 |

| Agricultural years | 1997-98 to 2019-20 |



\### Features



| Feature | Description |

|---------|-------------|

| State | State name |

| District | District name |

| Crop | Crop category |

| Year | Agricultural year |

| Season | Cultivation season |

| Area | Cultivated area |

| Area Units | Area measurement unit |

| Production | Recorded production |

| Production Units | Tonnes or bales |

| Yield | Production per unit area |



\### Target Variable



Yield is the proposed target for supervised regression.



Yield = Production / Area



Production must be excluded from pre-season prediction

features to prevent target leakage.



\### Preprocessing Performed



\- Maharashtra data extraction

\- Missing value investigation

\- Duplicate record validation

\- Crop name standardization

\- Production unit verification

\- Yield consistency validation

\- Crop-wise IQR outlier detection

\- Data quality flag creation



\### Processed Output



`processed/maharashtra\_yield\_audited.csv`



Shape: 17,922 rows × 21 columns



A preliminary candidate subset contains 16,917 records

with positive production measured in tonnes.



Further anomaly investigation and validation are required

before model training.



\## 2. Soil Health Card Dataset



\*\*Dataset:\*\* Soil Nutrient Analysis



\*\*Source:\*\* Government of India – Soil Health Card Portal



\*\*Portal:\*\* https://soilhealth.dac.gov.in/



\*\*File:\*\* soil-nutrient-analysis.csv



\### Dataset Summary



| Attribute | Value |

|-----------|-------|

| Maharashtra records | 551,955 |

| Districts | 34 |

| Blocks | 344 |

| Soil parameters | 12 |

| Village-year profiles | 19,032 |

| Agricultural years | 2023-24 and 2024-25 |



\### Soil Parameters



\- Nitrogen

\- Phosphorus

\- Potassium

\- Organic Carbon

\- Soil pH

\- Electrical Conductivity

\- Boron

\- Copper

\- Iron

\- Manganese

\- Sulphur

\- Zinc



\### Preprocessing Performed



\- Chunk-based data loading

\- Maharashtra-specific filtering

\- Missing value analysis

\- Duplicate key investigation

\- Village-level aggregation

\- Nutrient category analysis

\- Nutrient coverage validation

\- Exploratory category share calculation



\### Processed Outputs



\- maharashtra\_soil.csv

\- soil\_profile\_provisional.csv

\- soil\_category\_shares\_exploratory.csv

\- soil\_mismatch\_investigation.csv



\### Data Quality Observations



\- 27 duplicate category groups identified.

\- 90.07% of village-year profiles have equal nutrient totals.

\- 1,889 profiles have unequal nutrient totals.

\- 121 profiles contain missing exploratory category shares.



The exact definition of the value column is awaiting

source confirmation.



\## 3. Planned Datasets



| Dataset | Purpose | Status |

|---------|---------|--------|

| Historical rainfall | Weather analysis | Pending |

| Temperature and humidity | Climate analysis | Pending |

| IMD seasonal forecasts | Pre-season planning | Pending |

| ENSO indicators | Climate risk assessment | Pending |

| Irrigation availability | Water assessment | Pending |

| Market prices | Revenue estimation | Pending |

| Cultivation costs | Profitability analysis | Pending |

| Updated crop production | Recent yield analysis | Pending |



\## Important Limitations



The current crop yield and soil datasets cover different

time periods.



They cannot be directly joined by agricultural year

without additional historical or updated data.



All preprocessing decisions must be validated before

training predictive models.



\## Data Usage



Users should obtain datasets from their respective

providers and follow applicable licensing conditions.



Raw datasets are excluded from this repository.

