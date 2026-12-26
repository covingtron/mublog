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
    assert '\n  backend "s3" {' in generated
    assert '\nprovider "cloudflare" {}' in generated
    assert 'count = terraform.workspace == "main" ? 1 : 0' in generated
    assert generated.count('script = cloudflare_workers_script.this.script_name\n') == 4
    assert '? "cov.ing/ton/*" : "${terraform.workspace}.cov.ing/ton/*"' in generated
    assert '? "cov.ing/api/*" : "${terraform.workspace}.cov.ing/api/*"' in generated
    assert 'cov.ing/*"' not in generated
    assert 'key = "mublog.tfstate"' in generated
    assert 'workspace_key_prefix = "mublog"' in generated
    assert 'use_lockfile = "true"' in generated
