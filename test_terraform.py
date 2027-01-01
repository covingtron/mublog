"""Exercise deployment synthesis through the same entry point used by mise."""

from os import environ
from pathlib import Path
from shutil import copy
from subprocess import check_call
from sys import executable


def test_terraform_synthesis(tmp_path: Path):
    directory = Path('deploys/mublog/terraform')
    target = tmp_path / directory
    target.mkdir(parents=True)
    copy(directory / 'main.py', target / 'main.py')
    check_call(
        [executable, '-m', 'helicopyter', 'mublog', '--format_with=cat'],
        cwd=tmp_path,
        env={**environ, 'CLOUDFLARE_ACCOUNT_ID': 'test-account', 'CLOUDFLARE_ZONE_ID': 'test-zone'},
    )
    generated = (target / 'main.tf').read_text()
    assert 'cov.ing/*"' not in generated
    assert 'count = terraform.workspace == "main" ? 1 : 0' in generated
    assert r'http.host eq \"cov.ing\" and http.request.uri.path eq \"/\"' in generated
