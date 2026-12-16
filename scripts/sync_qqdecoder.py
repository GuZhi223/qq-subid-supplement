"""Build exact version hints from CattaFish/qqDecoder's public data, not its code."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen


URL = 'https://raw.githubusercontent.com/CattaFish/qqDecoder/main/data/qq_subid_map.json'
OUTPUT = Path(__file__).resolve().parents[1] / 'supplemental/qqdecoder.json'
PLATFORMS = {'Windows': 'windows', 'macOS': 'macos', 'Linux': 'linux',
             'iOS': 'ios', 'Android': 'mobile', 'HarmonyOS': 'harmony'}
ARCH = {'X86': 'x86', 'X64': 'x64', 'Arm': 'arm', 'Arm64': 'arm64', 'LoongArch': 'loongarch',
        'LoongArch64': 'loongarch64', 'Mips': 'mips', 'Universal': 'universal'}


def normalize(records):
    hints = {}
    for sid, rows in records.items():
        if not re.fullmatch(r'[1-9][0-9]{8}', sid) or not rows:
            continue
        claims = {(row['platform'], row['version']) for row in rows}
        cpus = {ARCH[row['arch']] for row in rows if row.get('arch') in ARCH}
        for arch in ('arm', 'loongarch'):
            if arch in cpus and (arch + '64' in cpus or any(
                    arch + '64' in urlsplit(row.get('source_url') or '').path.lower() for row in rows)):
                cpus.remove(arch)
                cpus.add(arch + '64')
        if len(claims) != 1 or len(cpus) > 1:
            continue
        name, version = claims.pop()
        platform = PLATFORMS.get(name)
        match = re.fullmatch(r'([0-9]+\.[0-9]+\.[0-9]+)[.-]([0-9]+)(?:-Beta)?', version)
        if not platform or not match:
            continue
        release, build = match.groups()
        if platform == 'mobile' and (len(build) < 4 or release.startswith('4.')):
            continue  # short versions and TIM are not Android QQ builds
        desktop = platform in ('windows', 'macos', 'linux')
        version = release + ('-' if desktop else '.') + build
        if platform == 'ios':
            version += '-iOS'
        if platform == 'harmony':
            version += '-Harmony'
        hint = {'platform': platform, 'version': version}
        if desktop and cpus:
            hint['architecture'] = cpus.pop()
        hints[sid] = hint
    return hints


def main():
    with urlopen(URL, timeout=25) as response:
        hints = normalize(json.load(response))
    if not hints:
        raise ValueError('No usable qqDecoder records; keeping previous data')
    # One ID per line keeps diffs small. Never publish source URLs or store labels.
    lines = [json.dumps(sid) + ':' + json.dumps(hints[sid], separators=(',', ':'))
             for sid in sorted(hints)]
    data = ('{\n' + ',\n'.join(lines) + '\n}\n').encode('utf-8')
    OUTPUT.parent.mkdir(exist_ok=True)
    tmp = OUTPUT.with_suffix('.tmp')
    tmp.write_bytes(data)
    tmp.replace(OUTPUT)
    print(f'qqDecoder: {len(hints)} unique version hints, {len(data)} bytes')


if __name__ == '__main__':
    main()
