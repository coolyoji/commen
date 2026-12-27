"""Record checked local evidence after generating and testing the Dec 27 bundle."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATE = '2026-12-27'
WORK = ROOT / ('.work-' + DATE)


def read(path):
    return path.read_text(encoding='utf-8')


def load(path):
    return json.loads(read(path))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def artifact(path):
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    static = load(WORK / 'static-checks.json')
    browser = load(WORK / 'browser-checks.json')
    assert static['status'] == 'passed'
    assert [r['width'] for r in browser['results']] == [360, 390, 1024, 1440]
    for r in browser['results']:
        assert r['documentWidth'] == r['width']
        assert r['pairs'] == 13 and r['aligned'] and r['math'] > 0
        assert not any(r[k] for k in ['duplicateIds', 'missingAnchors', 'mathErrors',
                                     'clippedDisplayMath', 'errors'])
        assert all(i['loaded'] for i in r['images'])
        assert all(t['passed'] for t in r['tableScroll'])
        assert all(r[k] for k in ['chineseMode', 'bilingualRestored', 'toc', 'zoom',
                                 'nativeZoom', 'escape', 'close'])
        assert r['width'] > 900 or r['mobileToc']
    assert all(r['documentWidth'] == r['width'] and not r['mathErrors']
               for r in browser['daily'])

    source_path = ROOT / 'research/source-manifest' / (DATE + '.json')
    manifest = load(source_path)
    cache_sources = {
        'contactgen-abs.html': 'https://arxiv.org/abs/2512.05079',
        'contactgen.html': 'https://arxiv.org/html/2512.05079v2',
        'project.html': 'https://contactgen3d.github.io/',
        'code-readme.md': 'https://raw.githubusercontent.com/minghanz/ContactGen3D/main/README.md',
        'code-setup.md': 'https://raw.githubusercontent.com/minghanz/ContactGen3D/main/SETUP.md',
        'code-feature-demo.sh': 'https://raw.githubusercontent.com/minghanz/ContactGen3D/main/scripts/run_feature_guidance.sh',
        'code-license.txt': 'https://raw.githubusercontent.com/minghanz/ContactGen3D/main/LICENSE',
        'download-cache/ContactGen3D-2512.05079v2.pdf': 'https://arxiv.org/pdf/2512.05079v2',
        '2510.21706-abs.html': 'https://arxiv.org/abs/2510.21706',
        '2510.21706-html.html': 'https://arxiv.org/html/2510.21706v1',
        '2607.03111-abs.html': 'https://arxiv.org/abs/2607.03111',
        '2607.03111-html.html': 'https://arxiv.org/html/2607.03111v2',
        'lomm-abs.html': 'https://arxiv.org/abs/2507.19754',
        'lomm-html.html': 'https://arxiv.org/html/2507.19754v1',
        'fmmd-abs.html': 'https://arxiv.org/abs/2607.28698',
        'fmmd-html.html': 'https://arxiv.org/html/2607.28698v3',
        'refocus-abs.html': 'https://arxiv.org/abs/2612.33982',
        'refocus.html': 'https://arxiv.org/html/2612.33982v1',
        'refocus-api.xml': 'https://export.arxiv.org/api/query?id_list=2612.33982',
    }
    for old in manifest['cached_artifacts']:
        actual = artifact(ROOT / old['path'])
        assert actual['sha256'] == old['sha256'] and actual['bytes'] == old['bytes']
    manifest['sources'] = list(dict.fromkeys(manifest['sources'] + list(cache_sources.values())))
    manifest['cached_artifacts'] = [dict(artifact(WORK / name), source=url)
                                    for name, url in cache_sources.items()]
    cached_urls = set(cache_sources.values())
    manifest['sources_without_retained_raw_response'] = [
        dict(source=url, evidence_limit='No separate raw HTTP response retained in this day cache; '
             'source list does not imply a cached or freshly re-fetched response.')
        for url in manifest['sources'] if url not in cached_urls]
    manifest['checked_at_utc'] = datetime.now(timezone.utc).isoformat()
    save(source_path, manifest)

    path = ROOT / 'research/audit' / (DATE + '.json')
    audit = load(path)
    audit['status'] = 'content and local acceptance passed; publication tracked separately'
    audit['static_acceptance'] = dict(static, report=artifact(WORK / 'static-checks.json'),
        math_strict='passed: no math validation findings')
    audit['visual_acceptance'] = dict(status='passed', viewports=[360, 390, 1024, 1440],
        daily_viewports=[390, 1440], report=artifact(WORK / 'browser-checks.json'),
        checks=['image loading', 'Chinese/English layout', 'language switching',
                'table local scrolling', 'TOC navigation', 'image zoom and native size',
                'Escape and close button', 'math rendering and clipping',
                'document overflow', 'duplicate anchors and page errors'],
        screenshot_inspection='Desktop top/failure and mobile formula/native zoom manually inspected; '
                              'other screenshots retained. Not every pixel or every PDF page inspected.',
        screenshots=[artifact(p) for p in sorted(WORK.glob('contactgen3d-*.png'))] +
                    [artifact(p) for p in sorted(WORK.glob('daily-*.png'))],
        evidence_storage='Local .work directory is intentionally not published; hashes and results are recorded here.')
    audit['quality_corrections'] = [
        'Only the new Dec 27 reader was optimized; no claim that historical readers were rewritten.',
        'Chinese-first aligned independent English paraphrases; extra teaching notes explicitly separated.',
        'A concrete occluded-bottle pipeline, source-linked figures, formula examples and failure cases.',
        'Measured geometry, inferred contacts, generative priors and unresolved hidden shape kept distinct.',
        'Independent research longform retained; no GPU, reproduction or transfer experiments run.']
    save(path, audit)
    print(json.dumps(dict(status='passed', sources=len(manifest['sources']),
                         cached_artifacts=len(cache_sources),
                         screenshots=len(audit['visual_acceptance']['screenshots'])), ensure_ascii=False))


if __name__ == '__main__':
    main()
