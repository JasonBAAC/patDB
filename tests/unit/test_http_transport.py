"""실제 HTTP 전송 (Q225-D HTTPS 기본·예외 정책, Q226-D Domain·Scheme·Port·Redirect 검증).
외부 네트워크 없이 127.0.0.1 로컬 서버로 검증."""
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from patent_collector.api import Client, HttpTransport, OfflineTransport, Request
from patent_collector.cli import main
from patent_collector.core import CoreError, ErrorCode


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/redirect'):
            self.send_response(302); self.send_header('Location', 'http://evil.example/'); self.end_headers(); return
        body = f'ok {self.path}'.encode()
        self.send_response(200); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

    def log_message(self, *a):
        pass


@pytest.fixture
def server():
    s = HTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{s.server_port}'
    s.shutdown(); s.server_close()


def transport(base, http_exception=True):
    return HttpTransport({'KIPRIS': base}, http_exceptions={'127.0.0.1'} if http_exception else set())


def test_get_with_params(server):
    res = transport(server)(Request('KIPRIS', 'x', 'GET', '/a/b', {'q': '1 2'}), 5)
    assert (res.status, res.body) == (200, b'ok /a/b?q=1+2')


def test_http_only_for_exception_hosts(server):
    with pytest.raises(CoreError) as e:
        transport(server, http_exception=False)
    assert e.value.code == ErrorCode.CONFIG  # Q225-D: HTTPS default


def test_redirect_not_followed(server):
    res = transport(server)(Request('KIPRIS', 'x', 'GET', '/redirect'), 5)
    assert res.status == 302  # Q226-D: redirect never followed


@pytest.mark.parametrize('path', ['//evil.example/x', 'http://evil.example/x', '/a/../b', 'a'])
def test_path_must_stay_on_registered_host(server, path):
    with pytest.raises(CoreError) as e:
        transport(server)(Request('KIPRIS', 'x', 'GET', path), 5)
    assert e.value.code == ErrorCode.INPUT


def test_unknown_provider_and_bad_base():
    with pytest.raises(CoreError):
        HttpTransport({'KIPRIS': 'ftp://plus.kipris.or.kr'})
    with pytest.raises(CoreError):
        HttpTransport({'KIPRIS': 'https://plus.kipris.or.kr'})(Request('USPTO', 'x', 'GET', '/'), 5)


def test_client_refuses_live_transport_without_opt_in(tmp_path, server):
    with pytest.raises(CoreError) as e:
        Client(transport(server), tmp_path, minimum=0)
    assert e.value.code == ErrorCode.GATE
    assert Client(transport(server), tmp_path, minimum=0, live=True).send(Request('KIPRIS', 'x', 'GET', '/z')) == b'ok /z'
    Client(OfflineTransport([]), tmp_path, minimum=0)  # offline unchanged


def test_cli_collect_kr_gates(tmp_path, monkeypatch):
    monkeypatch.delenv('KIPRIS_ACCESS_KEY', raising=False)
    args = ['collect-kr', '--workspace', str(tmp_path), '--open-date', '20150903']
    assert main(args) == ErrorCode.GATE                       # no --live
    assert main(args + ['--live']) == ErrorCode.GATE          # production disabled: bounded --limit required
    assert main(args + ['--live', '--limit', '0']) == ErrorCode.INPUT
    assert main(args + ['--live', '--limit', '1']) == ErrorCode.AUTH  # key only from environment
    assert main(['collect-kr', '--workspace', str(tmp_path), '--open-date', '2015-09-03', '--live', '--limit', '1']) == ErrorCode.INPUT


def test_cli_repeat_flag_parsed(tmp_path, monkeypatch):
    monkeypatch.delenv('KIPRIS_ACCESS_KEY', raising=False)
    base = ['collect-kr', '--workspace', str(tmp_path), '--open-date', '20150903', '--live']
    assert main(base + ['--limit', '100', '--repeat']) == ErrorCode.AUTH   # accepted up to the gate on the key
    assert main(base + ['--limit', '101', '--repeat']) == ErrorCode.INPUT  # batch never above 100
    assert main(base + ['--repeat']) == ErrorCode.GATE


def test_cli_reports_error_code(tmp_path, monkeypatch, capsys):
    """CoreError의 코드 이름을 출력 (키·URL은 포함하지 않음)."""
    import patent_collector.kr_pipeline as kr
    monkeypatch.setenv('KIPRIS_ACCESS_KEY', 'SECRET-KEY-VALUE-123')
    def boom(*a, **k): raise CoreError(ErrorCode.API)
    monkeypatch.setattr(kr, 'collect_kr', boom)
    rc = main(['collect-kr', '--workspace', str(tmp_path), '--open-date', '20150903', '--live', '--limit', '1'])
    err = capsys.readouterr().err
    assert rc == 2 and 'CoreError(API)' in err and 'SECRET' not in err
