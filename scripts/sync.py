"""Build unified AltStore / SideStore / Feather source.json from local apps/*/app.json."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS_DIR = ROOT / 'apps'
PREFERRED_ORDER = ['scatter', 'sendit', 'f50-manager', 'flowstream', 'pi-vnc']
LEGACY_FIELDS = ('version', 'versionDate', 'versionDescription', 'downloadURL', 'size')


def iter_app_paths():
    by_slug = {p.parent.name: p for p in sorted(APPS_DIR.glob('*/app.json'))}
    ordered = [by_slug.pop(slug) for slug in PREFERRED_ORDER if slug in by_slug]
    ordered.extend(by_slug[slug] for slug in sorted(by_slug))
    return ordered


def build_source():
    apps = []
    identifiers = set()
    app_paths = iter_app_paths()
    if not app_paths:
        raise ValueError('No apps/*/app.json files found')

    for path in app_paths:
        app = json.loads(path.read_text(encoding='utf-8'))
        for field in LEGACY_FIELDS:
            app.pop(field, None)
        identifier = app['bundleIdentifier']
        if identifier in identifiers:
            raise ValueError(f'Duplicate app: {identifier}')
        identifiers.add(identifier)
        versions = app.get('versions')
        if not versions:
            raise ValueError(f'Missing versions: {identifier}')
        seen_versions = set()
        for version in versions:
            ver = version.get('version')
            if not ver or ver in seen_versions:
                raise ValueError(f'Invalid or duplicate version {ver!r} in {identifier}')
            seen_versions.add(ver)
            if not version.get('date'):
                raise ValueError(f'Missing date for {identifier} {ver}')
            url = version.get('downloadURL', '')
            size = version.get('size', 0)
            if not url.startswith('https://') or not isinstance(size, int) or size <= 0:
                raise ValueError(f'Invalid release entry for {identifier} {ver}')
        latest = versions[0]
        # Expose legacy top-level fields used by some signing / source clients.
        app.update(
            version=latest['version'],
            versionDate=latest['date'],
            versionDescription=latest.get('localizedDescription', ''),
            downloadURL=latest['downloadURL'],
            size=latest['size'],
        )
        apps.append(app)

    return {
        'name': 'atsrxL Apps',
        'identifier': 'com.atsrxl.altrepo',
        'subtitle': '个人 iOS / iPadOS 应用合集',
        'description': 'Scatter、SendIt、F50 Manager、映流 FlowStream 与 Pi VNC 的统一公开分发源。',
        'website': 'https://github.com/atsrxL/alt-repo',
        'iconURL': 'https://raw.githubusercontent.com/atsrxL/alt-repo/main/apps/scatter/icon.png',
        'tintColor': '7564CF',
        'apps': apps,
        'news': [],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Exit non-zero if source.json is out of sync.')
    args = parser.parse_args(argv)

    output = build_source()
    rendered = json.dumps(output, ensure_ascii=False, indent=2) + '\n'
    target = ROOT / 'source.json'

    if args.check:
        current = target.read_text(encoding='utf-8') if target.exists() else ''
        if current != rendered:
            print('source.json is out of sync with apps/*/app.json; run python3 scripts/sync.py', file=sys.stderr)
            return 1
        print('OK: source.json matches apps/*/app.json (' + ', '.join(a['name'] + ' ' + a['version'] for a in output['apps']) + ')')
        return 0

    target.write_text(rendered, encoding='utf-8')
    print('Updated source.json: ' + ', '.join(a['name'] + ' ' + a['version'] for a in output['apps']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
