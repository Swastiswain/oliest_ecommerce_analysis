"""Smoke tests for the local dashboard using the committed exports."""
import json
import shutil
import subprocess
import threading
from urllib.request import urlopen

import pytest

from app import Dashboard, ROOT, ThreadingHTTPServer, dashboard_data


def test_server():
    with ThreadingHTTPServer(("127.0.0.1", 0), Dashboard) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            for path in ["/", "/style.css", "/app.js"]:
                with urlopen(base + path) as response:
                    assert response.read()
            with urlopen(base + "/data.json") as response:
                assert json.load(response) == dashboard_data()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.skipif(not shutil.which("node"), reason="Node required for JS smoke test")
def test_views():
    subprocess.run(["node", "tests/views.cjs"], cwd=ROOT, check=True,
                   input=json.dumps(dashboard_data()), text=True)


def test_static_site(tmp_path):
    from build_site import build_site

    build_site(tmp_path)
    assert {p.name for p in tmp_path.iterdir()} == {
        "index.html", "style.css", "app.js", "data.json"
    }
    assert json.loads((tmp_path / "data.json").read_text()) == dashboard_data()
