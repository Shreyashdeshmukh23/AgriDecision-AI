"""Run manually after collecting/reviewing data: python -m models.train ..."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from .yield_model import ARTIFACT, build_model, prepare_data, features, coverage, supported, CAT

def metrics(y, p):
    return {'mae_t_ha': float(mean_absolute_error(y, p)),
            'rmse_t_ha': float(np.sqrt(mean_squared_error(y, p))),
            'r2': float(r2_score(y, p)) if len(y) > 1 and np.var(y) > 0 else None}

def train(csv, profile='baseline', holdout_years=3, include_zero=False, output=ARTIFACT):
    raw = pd.read_csv(csv)
    d = prepare_data(raw, profile, include_zero)
    years = sorted(d.Start_Year.unique())
    if holdout_years < 1 or len(years) <= holdout_years + 2:
        raise ValueError('Need at least three training years plus holdout years.')
    cutoff = years[-holdout_years]
    tr, te = d[d.Start_Year < cutoff].copy(), d[d.Start_Year >= cutoff].copy()
    crop_years, combo_years = coverage(tr)
    mask = supported(te, crop_years, combo_years)
    evaluated = te[mask].copy()
    if evaluated.empty:
        raise ValueError('No supported held-out rows; collect more history.')
    fs = features(profile)
    model = build_model(profile)
    model.fit(tr[fs], tr.Yield)
    pred = model.predict(evaluated[fs])
    median = tr.groupby(CAT).Yield.median().to_dict()
    benchmark = np.array([median[k] for k in evaluated[CAT].itertuples(index=False, name=None)])
    evaluated['prediction'] = pred
    by_crop = {c: {'n': len(g), **metrics(g.Yield, g.prediction)} for c,g in evaluated.groupby('Crop')}
    report = {'profile': profile, 'candidate_rows': len(d), 'excluded_rows': len(raw)-len(d),
              'train_rows': len(tr), 'holdout_rows': len(te), 'evaluated_rows': len(evaluated),
              'holdout_coverage': len(evaluated)/len(te), 'train_years': [int(tr.Start_Year.min()),int(tr.Start_Year.max())],
              'holdout_years': [int(te.Start_Year.min()),int(te.Start_Year.max())],
              'random_forest': metrics(evaluated.Yield, pred), 'historical_median': metrics(evaluated.Yield, benchmark),
              'by_crop': by_crop, 'includes_confirmed_zero_yield': include_zero,
              'note': 'Fixed model evaluated on later years. No tuning on holdout; review metrics before use.'}
    # Refit only after fixed-protocol evaluation, using all eligible historical rows.
    final_model = build_model(profile).fit(d[fs], d.Yield)
    crop_years, combo_years = coverage(d)
    bundle = {'schema_version': 1, 'profile': profile, 'features': fs, 'pipeline': final_model,
              'crop_years': crop_years, 'combo_years': combo_years, 'last_year': int(d.Start_Year.max()),
              'report': report, 'created_at': datetime.now(timezone.utc).isoformat()}
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, output)
    output.with_suffix('.metrics.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return report

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, default=Path(__file__).resolve().parents[2]/'data'/'processed'/'maharashtra_yield_audited.csv')
    p.add_argument('--profile', choices=['baseline','enriched'], default='baseline')
    p.add_argument('--holdout-years', type=int, default=3)
    p.add_argument('--include-verified-zero-yields', action='store_true', help='Only after independently verifying all explicit zero-production rows.')
    p.add_argument('--output', type=Path, default=ARTIFACT)
    args = p.parse_args()
    print(json.dumps(train(args.data, args.profile, args.holdout_years, args.include_verified_zero_yields, args.output), indent=2))
