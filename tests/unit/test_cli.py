import json
import pytest
import yaml
from patent_collector.cli import main, load_config

def test_version(capsys):
    assert main(['version']) == 0
    assert capsys.readouterr().out.strip() == '0.58.0'

def test_defaults():
    c=load_config()
    assert c['partition_mode']=='COUNTRY_YEAR'
    assert c['uspto_documents_weekly_limit']==1200000
    assert c['production_enabled'] is False

def test_init(tmp_path):
    args=['init','--workspace',str(tmp_path)]
    assert main(args)==0
    p=tmp_path/'configs/default.yaml'; p.write_text('keep')
    assert main(args)==0 and p.read_text()=='keep'

@pytest.mark.parametrize('raw',['[]','x: [','','production_enabled: true'])
def test_invalid(tmp_path,raw):
    p=tmp_path/'bad.yaml'; p.write_text(raw)
    assert main(['--config',str(p),'config','validate'])==2

def test_production(tmp_path):
    c=load_config(); c['production_enabled']=True
    p=tmp_path/'bad.yaml'; p.write_text(yaml.safe_dump(c))
    assert main(['--config',str(p),'config','validate'])==2

def test_show(capsys,monkeypatch):
    monkeypatch.setenv('USPTO_API_KEY','SECRET_TEST')
    assert main(['config','show'])==0
    assert 'SECRET_TEST' not in capsys.readouterr().out

def test_doctor(tmp_path,capsys,monkeypatch):
    monkeypatch.setenv('USPTO_API_KEY','SECRET_TEST')
    assert main(['doctor','--workspace',str(tmp_path)]) in (0,1)
    out=capsys.readouterr().out
    assert 'SECRET_TEST' not in out and json.loads(out)['api_tested'] is False

def test_validate(): assert main(['config','validate'])==0
