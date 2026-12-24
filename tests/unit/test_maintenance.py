import pytest
from patent_collector.maintenance import journal_guard
from patent_collector.operation_journal import OperationJournal, tracked
from patent_collector.pagination import journal_page
from patent_collector.page_generation import rotate_epochs
from patent_collector.revision_recovery import report_journal

def test_exclusive_blocks_readers_and_tracked_writer(tmp_path):
    OperationJournal(tmp_path).close()
    with journal_guard(tmp_path, exclusive=True):
        for call in (lambda: journal_page(tmp_path,'operations'), lambda: report_journal(tmp_path), lambda: rotate_epochs(tmp_path)):
            with pytest.raises(ValueError, match='lock unavailable'): call()
        with pytest.raises(ValueError, match='lock unavailable'):
            with tracked(tmp_path,'US',2026,'x'): pass
    assert journal_page(tmp_path,'operations')['exists']

def test_shared_blocks_rotation(tmp_path):
    OperationJournal(tmp_path).close()
    with journal_guard(tmp_path):
        with journal_guard(tmp_path):
            with pytest.raises(ValueError, match='lock unavailable'): rotate_epochs(tmp_path)
    assert rotate_epochs(tmp_path)==1

def test_direct_writer_blocks_rotation(tmp_path):
    op = OperationJournal(tmp_path)
    try:
        with pytest.raises(ValueError, match='lock unavailable'):
            rotate_epochs(tmp_path)
    finally:
        op.close()
    assert rotate_epochs(tmp_path) == 1

def test_exclusive_blocks_direct_writer(tmp_path):
    with journal_guard(tmp_path, exclusive=True):
        with pytest.raises(ValueError, match='lock unavailable'):
            OperationJournal(tmp_path)

def test_existing_lock_readonly(tmp_path):
    OperationJournal(tmp_path).close()
    path = tmp_path / 'journal-maintenance.sqlite'
    path.chmod(0o444)
    try:
        assert report_journal(tmp_path)['exists']
    finally:
        path.chmod(0o644)

def test_cross_process_lock_release(tmp_path):
    import subprocess, sys, os
    from pathlib import Path
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[2]/'src'))
    code = 'from patent_collector.maintenance import journal_guard; import sys,time\nwith journal_guard(sys.argv[1],exclusive=True):\n print("ready",flush=True); time.sleep(60)'
    OperationJournal(tmp_path).close()
    p = subprocess.Popen([sys.executable,'-u','-c',code,str(tmp_path)],stdout=subprocess.PIPE,env=env,text=True)
    try:
        assert p.stdout.readline().strip() == 'ready'
        with pytest.raises(ValueError,match='lock unavailable'): report_journal(tmp_path)
    finally:
        p.kill(); p.wait(timeout=5); p.stdout.close()
    assert report_journal(tmp_path)['exists']

@pytest.mark.parametrize('replace', [False, True])
def test_lock_identity_changed(tmp_path, replace):
    OperationJournal(tmp_path).close()
    path = tmp_path / 'journal-maintenance.sqlite'
    with pytest.raises(ValueError, match='lock identity changed'):
        with journal_guard(tmp_path) as check:
            path.rename(tmp_path / 'old-lock.sqlite')
            if replace:
                path.touch()
            check()

def test_init_failure_releases_lock(tmp_path, monkeypatch):
    import patent_collector.operation_journal as mod
    def fail(*args):
        raise RuntimeError('injected')
    with monkeypatch.context() as m:
        m.setattr(mod, 'install', fail)
        with pytest.raises(RuntimeError, match='injected'):
            OperationJournal(tmp_path)
    with journal_guard(tmp_path, exclusive=True):
        pass

def test_anchor_rejects_replacement_on_new_guard(tmp_path):
    OperationJournal(tmp_path).close()
    path = tmp_path / 'journal-maintenance.sqlite'
    path.rename(tmp_path / 'old-lock.sqlite')
    path.touch()
    with pytest.raises(ValueError, match='lock identity changed'):
        with journal_guard(tmp_path): pass

def test_anchor_rejects_missing_lock_without_recreating(tmp_path):
    OperationJournal(tmp_path).close()
    path = tmp_path / 'journal-maintenance.sqlite'
    path.unlink()
    with pytest.raises(ValueError, match='lock identity changed'):
        with journal_guard(tmp_path): pass
    assert not path.exists()

@pytest.mark.parametrize('remove_primary', [False, True])
def test_initialized_anchor_loss_fails_closed(tmp_path, remove_primary):
    OperationJournal(tmp_path).close()
    anchor = tmp_path / 'journal-maintenance.anchor'
    anchor.unlink()
    if remove_primary:
        (tmp_path / 'journal-maintenance.sqlite').unlink()
    with pytest.raises(ValueError, match='anchor'):
        with journal_guard(tmp_path): pass
    assert not anchor.exists()


def test_legacy_anchor_adoption(tmp_path):
    OperationJournal(tmp_path).close()
    (tmp_path / 'journal-maintenance.initialized').unlink()
    with journal_guard(tmp_path): pass
    assert (tmp_path / 'journal-maintenance.initialized').is_file()
