from pathlib import Path

import yaml

from patent_collector.config import load_config

ROOT = Path(__file__).resolve().parents[2]
COPIES = [ROOT / 'configs/default.yaml', ROOT / 'migrations/configs/default.yaml',
          ROOT / 'src/patent_collector/resources/default.yaml']


def test_partition_year_basis_is_document_publication_year():
    # Q127-D: COUNTRY_YEAR의 연도 기준은 문헌 발행연도
    cfg = load_config()
    assert cfg['partition_mode'] == 'COUNTRY_YEAR'
    assert cfg['partition_year_basis'] == 'DOCUMENT_PUBLICATION_YEAR'
    assert cfg['production_enabled'] is False


def test_working_config_copies_identical():
    texts = {p: p.read_text(encoding='utf-8') for p in COPIES}
    assert len(set(texts.values())) == 1, [str(p) for p in texts]
    assert yaml.safe_load(texts[COPIES[0]])['partition_year_basis'] == 'DOCUMENT_PUBLICATION_YEAR'
