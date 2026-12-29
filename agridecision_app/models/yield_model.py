"""Pre-season district-level yield estimator. No training happens on import."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

CAT = ['District', 'Crop', 'Season']
ENV = {'Soil_pH': (0, 14), 'Nitrogen_kg_ha': (0, None), 'Phosphorus_kg_ha': (0, None),
       'Potassium_kg_ha': (0, None), 'Season_Rainfall_Forecast_mm': (0, None),
       'Season_Temperature_Forecast_C': (-50, 65), 'Irrigation_Available': (0, 1)}
ANOMALIES = ['Maize_Anomaly_Flag', 'Sesamum_Anomaly_Flag', 'Rice_Anomaly_Flag']
MIN_CROP_YEARS = 3
MIN_COMBO_YEARS = 2
ARTIFACT = Path(__file__).resolve().parents[1] / 'artifacts' / 'yield_model.joblib'

def features(profile='baseline'):
    if profile not in ('baseline', 'enriched'):
        raise ValueError('Unknown model profile')
    return CAT + ['Start_Year'] + (list(ENV) if profile == 'enriched' else [])

def build_model(profile='baseline'):
    """Unfitted sklearn pipeline. Area, production, target-derived flags are excluded."""
    numeric = [f for f in features(profile) if f not in CAT]
    preprocessing = ColumnTransformer([
        ('categories', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CAT),
        ('numbers', 'passthrough', numeric),
    ])
    return Pipeline([('preprocess', preprocessing), ('regressor', RandomForestRegressor(
        n_estimators=200, min_samples_leaf=5, max_features=0.8, random_state=42, n_jobs=-1))])

def prepare_data(df, profile='baseline', include_zero=False):
    required = set(CAT + ['State', 'Year', 'Area', 'Area Units', 'Production', 'Production Units', 'Yield'] + ANOMALIES)
    if profile == 'enriched':
        required.update(ENV)
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError('Missing columns: ' + ', '.join(missing))
    d = df.copy()
    d = d[d.State.eq('Maharashtra') & d['Production Units'].eq('Tonnes') & d['Area Units'].eq('Hectare')].copy()
    d['Crop'] = d.Crop.replace({'other oilseeds': 'Other oilseeds'})
    for c in ['Area', 'Production', 'Yield'] + ANOMALIES:
        d[c] = pd.to_numeric(d[c], errors='coerce')
    d = d[d[ANOMALIES].eq(0).all(axis=1)].copy()
    valid = d[CAT].notna().all(axis=1) & np.isfinite(d[['Area','Production','Yield']]).all(axis=1)
    valid &= d.Area.gt(0) & d.Production.ge(0) & d.Yield.ge(0)
    valid &= np.isclose(d.Yield, d.Production / d.Area, rtol=1e-5, atol=1e-8)
    if not include_zero:
        valid &= d.Production.gt(0) & d.Yield.gt(0)
    d = d[valid].copy()
    year = d.Year.astype('string').str.extract(r'^(\d{4})-(\d{2})$')
    start = pd.to_numeric(year[0], errors='coerce')
    end = pd.to_numeric(year[1], errors='coerce')
    valid_year = start.notna() & end.eq((start + 1) % 100)
    if not valid_year.all():
        raise ValueError('Invalid agricultural year detected; inspect before training.')
    d['Start_Year'] = start.astype(int)
    if d.duplicated(CAT + ['Start_Year']).any():
        raise ValueError('Duplicate district/crop/season/year keys; reconcile before training.')
    if profile == 'enriched':
        for name, (low, high) in ENV.items():
            d[name] = pd.to_numeric(d[name], errors='coerce')
            ok = np.isfinite(d[name]) & d[name].ge(low)
            if high is not None:
                ok &= d[name].le(high)
            if name == 'Irrigation_Available':
                ok &= d[name].isin([0, 1])
            if not ok.all():
                raise ValueError(f'{name} has missing or invalid values. Reconcile enriched data first.')
    if d.empty:
        raise ValueError('No eligible rows.')
    return d

def coverage(d):
    crops = d.groupby('Crop').Start_Year.nunique().to_dict()
    combos = d.groupby(CAT).Start_Year.nunique().to_dict()
    return crops, combos

def supported(d, crops, combos):
    return pd.Series([crops.get(c, 0) >= MIN_CROP_YEARS and combos.get((di,c,s), 0) >= MIN_COMBO_YEARS
                      for di,c,s in d[CAT].itertuples(index=False, name=None)], index=d.index)

def predict_crop(bundle, row):
    crop = row['Crop']
    key = tuple(row[c] for c in CAT)
    if bundle['crop_years'].get(crop, 0) < MIN_CROP_YEARS or bundle['combo_years'].get(key, 0) < MIN_COMBO_YEARS:
        return {'crop': crop, 'status': 'insufficient_history', 'message': 'Requires at least 3 crop years and 2 years for this district/crop/season combination.'}
    year = row['Start_Year']
    if year <= bundle['last_year']:
        return {'crop': crop, 'status': 'unsupported_year', 'message': 'This interface forecasts years after the training period only.'}
    x = pd.DataFrame([row], columns=bundle['features'])
    prediction = float(bundle['pipeline'].predict(x)[0])
    if not np.isfinite(prediction) or prediction < 0:
        raise ValueError('Invalid model output')
    return {'crop': crop, 'status': 'predicted', 'yield_t_ha': prediction,
            'history_years': int(bundle['combo_years'][key]),
            'years_after_training': int(year - bundle['last_year'])}
