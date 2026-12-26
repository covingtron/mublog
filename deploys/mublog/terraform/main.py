"""Terraform configuration for mublog."""

from os import environ

from helicopyter import Block, only_main, provide, resource
from helicopyter.cloudflare import jam

# Asset-only redeploys failed with "inconsistent result after apply" for:
# * startup_time_ms until 5.29.0
#   https://github.com/cloudflare/terraform-provider-cloudflare/issues/7446
# * etag through 5.30.0; the next release should fix it, making jam()'s workers_tag unnecessary
#   https://github.com/cloudflare/terraform-provider-cloudflare/issues/7532
provide('cloudflare/cloudflare', '5.30.0')

script = jam('cov.ing/ton/')
del script.attributes['content'], script.attributes['main_module']
del script.attributes['assets']['config']['run_worker_first']
Block('moved')(**{
    'from': Block('cloudflare_workers_route.ton'),
    'to': Block('cloudflare_workers_route.this'),
})

resource.cloudflare_workers_route.robots(
    pattern=Block(
        'terraform.workspace == "main"'
        ' ? "cov.ing/robots.txt" : "${terraform.workspace}.cov.ing/robots.txt"'
    ),
    script=script.script_name,
    zone_id=environ['CLOUDFLARE_ZONE_ID'],
)

with only_main():
    resource.cloudflare_ruleset.append_slash(
        kind='zone',
        name='append-slash',
        phase='http_request_dynamic_redirect',
        zone_id=environ['CLOUDFLARE_ZONE_ID'],
        rules=[
            {
                'action': 'redirect',
                'action_parameters': {
                    'from_value': {
                        'preserve_query_string': True,
                        'status_code': 301,
                        'target_url': {'expression': 'concat(http.request.uri.path, "/")'},
                    }
                },
                'description': 'Append slash',
                'expression': (
                    'not ends_with(http.request.uri.path, "/")'
                    'and not http.request.uri.path contains "."'
                    'and not starts_with(http.request.uri.path, "/assets/")'
                ),
            },
            {
                'action': 'redirect',
                'action_parameters': {
                    'from_value': {
                        'preserve_query_string': True,
                        'status_code': 301,
                        'target_url': {'value': '/ton/'},
                    }
                },
                'description': 'Redirect root to ton',
                'expression': 'http.request.uri.path eq "/"',
            },
        ],
    )
