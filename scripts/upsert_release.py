"""Upsert a release version into apps/<app>/app.json and rebuild source.json."""
import argparse
import datetime as dt
import json
from pathlib import Path

import sync

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', required=True, help='App folder slug under apps/, e.g. scatter, pi-vnc')
    parser.add_argument('--version', required=True, help='Marketing version string, e.g. 0.9.16')
    parser.add_argument('--build', required=True, help='Build version string, e.g. 18')
    parser.add_argument('--date', default=dt.date.today().isoformat(), help='Release date (YYYY-MM-DD or ISO8601)')
    parser.add_argument('--url', required=True, help='HTTPS download URL to the .ipa release asset')
    parser.add_argument('--size', required=True, type=int, help='IPA size in bytes')
    parser.add_argument('--min-os', default=None, help='Minimum iOS/iPadOS version; defaults to previous latest')
    parser.add_argument('--notes', default='', help='Release notes (localizedDescription)')
    args = parser.parse_args(argv)

    app_path = ROOT / 'apps' / args.app / 'app.json'
    if not app_path.exists():
        raise SystemExit(f'App metadata not found: {app_path}')
    if not args.url.startswith('https://') or args.size <= 0:
        raise SystemExit('URL must start with https:// and size must be > 0')

    app = json.loads(app_path.read_text(encoding='utf-8'))
    versions = app.get('versions', [])
    min_os = args.min_os or (versions[0].get('minOSVersion') if versions else '17.0')

    entry = {
        'version': args.version,
        'buildVersion': str(args.build),
        'date': args.date,
        'localizedDescription': args.notes,
        'downloadURL': args.url,
        'size': args.size,
        'minOSVersion': min_os,
    }
    remaining = [v for v in versions if v.get('version') != args.version]
    app['versions'] = [entry] + remaining
    app_path.write_text(json.dumps(app, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Updated {app_path.relative_to(ROOT)} -> {args.version} (build {args.build})')
    return sync.main([])


if __name__ == '__main__':
    raise SystemExit(main())
