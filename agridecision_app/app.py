"""Local API and static frontend. Start with python -m uvicorn app:app."""
from pathlib import Path
import json
import math
from typing import Optional
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from models.yield_model import ARTIFACT, ENV, predict_crop

ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT/'frontend'/'catalog.json').read_text(encoding='utf-8'))
app = FastAPI(title='AgriDecision AI', version='0.1.0')

def load_model():
    if not ARTIFACT.is_file():
        return None
    # Only load artifacts created locally by the trusted training script.
    try:
        bundle = joblib.load(ARTIFACT)
        if bundle['schema_version'] != 1:
            raise ValueError('Unsupported artifact schema')
        return bundle
    except Exception as exc:
        raise HTTPException(503, 'Model artifact cannot be loaded; retrain using the local environment.') from exc

class CropInput(BaseModel):
    crop: str
    price_inr_quintal: Optional[float] = Field(default=None, ge=0)
    cost_inr_ha: Optional[float] = Field(default=None, ge=0)

class Request(BaseModel):
    district: str
    season: str
    start_year: int = Field(ge=1997, le=2100)
    area_ha: float = Field(gt=0, le=100000)
    crops: list[CropInput] = Field(min_length=1, max_length=29)
    environment: dict[str, Optional[float]] = Field(default_factory=dict)

@app.get('/api/catalog')
def catalog():
    return CATALOG

@app.get('/api/status')
def status():
    b = load_model()
    if b is None:
        return {'trained': False, 'profile': None}
    return {'trained': True, 'profile': b['profile'], 'last_year': b['last_year'],
            'report': b['report'], 'created_at': b['created_at']}

@app.post('/api/predict')
def predict(req: Request):
    if req.district not in CATALOG['districts'] or req.season not in CATALOG['crops_by_season']:
        raise HTTPException(422, 'Invalid district or season.')
    valid_crops = CATALOG['crops_by_season'][req.season]
    if len({c.crop for c in req.crops}) != len(req.crops) or any(c.crop not in valid_crops for c in req.crops):
        raise HTTPException(422, 'Use distinct crop choices from the historical season catalog.')
    if not math.isfinite(req.area_ha):
        raise HTTPException(422, 'Invalid area.')
    for c in req.crops:
        for v in (c.price_inr_quintal, c.cost_inr_ha):
            if v is not None and not math.isfinite(v):
                raise HTTPException(422, 'Invalid market input.')
    b = load_model()
    if b is None:
        return {'status':'untrained', 'message':'Model not trained. Your scenario is valid; no yield or profit is estimated.',
                'results':[{'crop':c.crop,'status':'untrained'} for c in req.crops]}
    env = {}
    if b['profile'] == 'enriched':
        for name,(low,high) in ENV.items():
            v = req.environment.get(name)
            if v is None or not math.isfinite(v) or v < low or (high is not None and v > high) or (name == 'Irrigation_Available' and v not in (0,1)):
                raise HTTPException(422, f'Enriched model requires a valid {name}.')
            env[name] = v
    results = []
    for c in req.crops:
        row = {'District':req.district, 'Crop':c.crop, 'Season':req.season, 'Start_Year':req.start_year, **env}
        r = predict_crop(b,row)
        if r['status'] == 'predicted':
            r['production_t'] = r['yield_t_ha'] * req.area_ha
            if c.price_inr_quintal is not None and c.cost_inr_ha is not None:
                r['revenue_inr'] = r['production_t']*10*c.price_inr_quintal
                r['cost_inr'] = req.area_ha*c.cost_inr_ha
                r['net_inr'] = r['revenue_inr']-r['cost_inr']
        results.append(r)
    return {'status':'predicted', 'profile':b['profile'], 'last_year':b['last_year'], 'results':results,
            'message':'District-level estimate, not a farm-level guarantee. Market figures use your assumptions; no risk-adjusted recommendation.'}

app.mount('/', StaticFiles(directory=ROOT/'frontend', html=True), name='frontend')
