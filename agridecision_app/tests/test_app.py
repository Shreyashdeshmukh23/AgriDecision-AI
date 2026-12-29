"""Smoke tests use synthetic data only; no production model is trained."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from fastapi.testclient import TestClient
import app as module
from models.train import train
from models.yield_model import prepare_data, ANOMALIES, ENV

PAYLOAD = {'district':'WASHIM','season':'Kharif','start_year':2027,'area_ha':1,
           'crops':[{'crop':'Soyabean','price_inr_quintal':4000,'cost_inr_ha':20000}]}

def sample():
    rows=[]
    for y in range(2014,2020):
        for crop in ['Soyabean','Maize']:
            yield_value=1+(y-2014)*.1+(crop=='Maize')*.3
            rows.append({'State':'Maharashtra','District':'WASHIM','Crop':crop,'Year':f'{y}-{(y+1)%100:02}',
                         'Season':'Kharif','Area':100,'Area Units':'Hectare','Production':100*yield_value,
                         'Production Units':'Tonnes','Yield':yield_value,**{f:0 for f in ANOMALIES}})
    return pd.DataFrame(rows)

def test_untrained(tmp_path,monkeypatch):
    monkeypatch.setattr(module,'ARTIFACT',tmp_path/'absent.joblib')
    c=TestClient(module.app)
    assert c.get('/').status_code==200
    assert c.get('/api/status').json()['trained'] is False
    r=c.post('/api/predict',json=PAYLOAD).json()
    assert r['status']=='untrained' and 'yield_t_ha' not in r['results'][0]
    assert c.post('/api/predict',json={**PAYLOAD,'area_ha':0}).status_code==422

def test_training_and_prediction(tmp_path,monkeypatch):
    path=tmp_path/'sample.csv'; sample().to_csv(path,index=False)
    artifact=tmp_path/'model.joblib'
    report=train(path,holdout_years=2,output=artifact)
    assert report['holdout_years']==[2018,2019] and report['evaluated_rows']==4
    monkeypatch.setattr(module,'ARTIFACT',artifact)
    c=TestClient(module.app)
    assert c.get('/api/status').json()['trained'] is True
    r=c.post('/api/predict',json=PAYLOAD).json()['results'][0]
    assert r['status']=='predicted'
    assert abs(r['net_inr']-(r['yield_t_ha']*10*4000-20000))<1e-6
    assert c.post('/api/predict',json={**PAYLOAD,'district':'MUMBAI'}).json()['results'][0]['status']=='insufficient_history'
    assert c.post('/api/predict',json={**PAYLOAD,'start_year':2019}).json()['results'][0]['status']=='unsupported_year'

def test_filters():
    d=sample(); d.loc[0,'Maize_Anomaly_Flag']=1; d.loc[1,'Production']=None; d.loc[1,'Yield']=0
    assert len(prepare_data(d))==10

def test_enriched(tmp_path,monkeypatch):
    d=sample(); values=[7,100,30,100,600,27,1]; env=dict(zip(ENV,values))
    for k,v in env.items():d[k]=v
    path=tmp_path/'sample.csv';d.to_csv(path,index=False)
    artifact=tmp_path/'model.joblib';train(path,profile='enriched',holdout_years=2,output=artifact)
    monkeypatch.setattr(module,'ARTIFACT',artifact);c=TestClient(module.app)
    assert c.post('/api/predict',json=PAYLOAD).status_code==422
    assert c.post('/api/predict',json={**PAYLOAD,'environment':env}).json()['results'][0]['status']=='predicted'
