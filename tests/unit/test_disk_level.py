"""원문 9.2 저장공간 보호: 15GB 이상 NORMAL, 10~15GB 미만 WARNING, 5~10GB 미만 RESTRICTED,
3~5GB 미만 CRITICAL, 3GB 미만 EMERGENCY (GB = 10**9 bytes, min_free_bytes와 동일 단위)."""
import json
from collections import namedtuple

import pytest

from patent_collector.cli import main
from patent_collector.core import DiskLevel, disk_level

GB = 10**9


@pytest.mark.parametrize('free,level', [
    (15 * GB, 'NORMAL'), (15 * GB - 1, 'WARNING'), (10 * GB, 'WARNING'), (10 * GB - 1, 'RESTRICTED'),
    (5 * GB, 'RESTRICTED'), (5 * GB - 1, 'CRITICAL'), (3 * GB, 'CRITICAL'), (3 * GB - 1, 'EMERGENCY'), (0, 'EMERGENCY')])
def test_disk_level_thresholds(free, level):
    assert disk_level(free) == DiskLevel(level)


def test_disk_level_rejects_negative():
    with pytest.raises(ValueError):
        disk_level(-1)


def test_doctor_reports_disk_level(tmp_path, capsys, monkeypatch):
    usage = namedtuple('usage', 'total used free')
    monkeypatch.setattr('patent_collector.cli.shutil.disk_usage', lambda p: usage(100 * GB, 88 * GB, 12 * GB))
    assert main(['doctor', '--workspace', str(tmp_path)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out['disk_level'] == 'WARNING' and out['disk_ok'] is True
