"""Record source caches and acceptance evidence for the December 28 update."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATE = '2026-12-28'
WORK = ROOT / ('.work-' + DATE)


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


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
    cache_sources = {}
    versions = {'2607.20660': 'v1', '2612.25367': 'v1', '2608.09026': 'v1',
                '2609.05307': 'v1', '2609.38112': 'v1', '2601.01075': 'v3'}
    for identifier, version in versions.items():
        cache_sources[identifier + '-abs.html'] = 'https://arxiv.org/abs/' + identifier
        cache_sources[identifier + '-html.html'] = 'https://arxiv.org/html/' + identifier + version
    cache_sources.update({
        'axolotl-abs.html': 'https://arxiv.org/abs/2607.20660',
        'axolotl.html': 'https://arxiv.org/html/2607.20660v1',
        'axolotl-project.html': 'https://research.nvidia.com/labs/sil/projects/axolotl3d',
        'download-cache/Axolotl3D-2607.20660v1.pdf': 'https://arxiv.org/pdf/2607.20660v1',
    })
    for old in manifest['cached_artifacts']:
        actual = artifact(ROOT / old['path'])
        assert actual['sha256'] == old['sha256'] and actual['bytes'] == old['bytes']
    manifest['sources'] = list(dict.fromkeys(manifest['sources'] + list(cache_sources.values())))
    manifest['cached_artifacts'] = [dict(artifact(WORK / name), source=url)
                                    for name, url in cache_sources.items()]
    cached_urls = set(cache_sources.values())
    manifest['sources_without_retained_raw_response'] = [
        dict(source=url, evidence_limit='No separate raw HTTP response retained in this day cache; '
             'the source list does not imply a cached or freshly re-fetched response.')
        for url in manifest['sources'] if url not in cached_urls]
    manifest['cache_integrity_checked_at_utc'] = datetime.now(timezone.utc).isoformat()
    save(source_path, manifest)

    path = ROOT / 'research/audit' / (DATE + '.json')
    audit = load(path)
    audit['status'] = 'content and local acceptance passed; publication tracked separately'
    audit['static_acceptance'] = dict(static, report=artifact(WORK / 'static-checks.json'),
        math_strict='passed: no math validation findings')
    audit['visual_acceptance'] = dict(status='passed', viewports=[360, 390, 1024, 1440],
        daily_viewports=[390, 1440], report=artifact(WORK / 'browser-checks.json'),
        checks=['image loading', 'Chinese/English semantic-pair layout', 'language switching',
                'table local scrolling', 'TOC navigation', 'image zoom and native size',
                'Escape and close button', 'math rendering and clipping',
                'document overflow', 'duplicate anchors and page errors'],
        screenshot_inspection='Desktop architecture, augmentation and depth-failure comparisons, '
            'and mobile top, attention, dimensions, table and native zoom manually inspected. '
            'Other screenshots retained; not every pixel or every PDF page inspected.',
        screenshots=[artifact(p) for p in sorted(WORK.glob('axolotl3d-*.png'))] +
                    [artifact(p) for p in sorted(WORK.glob('daily-*.png'))],
        evidence_storage='Local .work cache is intentionally not published; hashes and results recorded here.')
    audit['quality_corrections'] = [
        'Only the new December 28 reader was optimized; no historical rewrite claimed.',
        'Chinese-first independent English paraphrases remain aligned; extra Chinese teaching notes separated.',
        'An occluded-toy-horse input connects cameras, masks, geometry tokens and generated shape.',
        'Four nearby source crops, formula calculations, failure cases and three-task transfer protocols included.',
        'Long attention, FFN and primitive-dimension expressions split by logical step; original operations retained.',
        'TOC target offset clears the sticky toolbar; navigation test waits for smooth scrolling to reach the heading.',
        'PDF page typography was clear: extraction damage was not attributed to a source equation error.',
        'AABB volume, point-token mask limits, coupled ablations and unequal baseline inputs explicitly explained.',
        'Full independent longform retained; no GPU, reproduction or transfer experiments run.']
    audit['paper_evidence_boundaries'] = [
        'No verified publicly runnable Axolotl3D code entry; upstream dependencies do not establish code release.',
        'Dataset totals are not evaluation-cell denominators; actual valid counts remain unverified.',
        'Predicted-depth tests use ground-truth scale/shift alignment and cameras; not uncalibrated reconstruction evidence.',
        'Image occlusion masking does not individually filter unreliable point tokens.',
        'Omni six-view occluded results do not win every metric; no-points ablation also removes fusion layers.',
        'Generated hidden geometry is a prior-conditioned hypothesis, not independently observed instance truth.',
        'Formal publication month and source Eq3 implementation dimension conventions remain unverified.']
    save(path, audit)
    print(json.dumps(dict(status='passed', sources=len(manifest['sources']),
                         cached_artifacts=len(cache_sources),
                         screenshots=len(audit['visual_acceptance']['screenshots'])), ensure_ascii=False))


if __name__ == '__main__':
    main()
