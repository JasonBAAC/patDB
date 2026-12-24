from pathlib import Path
from importlib.resources import files
import json, yaml, jsonschema
RES = files("patent_collector").joinpath("resources")

def load_config(path=None):
    raw = Path(path).read_text(encoding='utf-8') if path else RES.joinpath('default.yaml').read_text(encoding='utf-8')
    data = yaml.safe_load(raw)
    schema = json.loads(RES.joinpath('config.schema.json').read_text())
    schema['additionalProperties'] = False
    jsonschema.validate(data, schema)
    return data

