"""Record the actual local acceptance evidence for the December 29 update."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATE = '2026-12-29'
WORK = ROOT / ('.work-' + DATE)


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def artifact(path):
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    static = load(WORK / 'static-checks.json')
    browser = load(WORK / 'browser-checks.json')
    assert static['status'] == 'passed'
    assert [r['width'] for r in browser['results']] == [360, 390, 1024, 1440]
    for result in browser['results']:
        assert result['documentWidth'] == result['width']
        assert result['pairs'] == 20 and result['aligned'] and result['math'] > 0
        assert not any(result[key] for key in ['duplicateIds', 'missingAnchors', 'mathErrors',
                                              'clippedDisplayMath', 'errors'])
        assert all(image['loaded'] for image in result['images'])
        assert all(table['passed'] for table in result['tableScroll'])
        assert all(result[key] for key in ['chineseMode', 'bilingualRestored', 'toc', 'zoom',
                                          'nativeZoom', 'escape', 'close'])
        assert result['width'] > 900 or result['mobileToc']
    assert all(r['documentWidth'] == r['width'] and not r['mathErrors'] for r in browser['daily'])

    source_path = ROOT / 'research/source-manifest' / (DATE + '.json')
    manifest = load(source_path)
    for cached in manifest['cached_artifacts']:
        actual = artifact(ROOT / cached['path'])
        assert actual['sha256'] == cached['sha256'] and actual['bytes'] == cached['bytes']
    manifest['sources'] = list(dict.fromkeys(manifest['sources'] +
                                            [a['source'] for a in manifest['cached_artifacts']]))
    cached_urls = {a['source'] for a in manifest['cached_artifacts']}
    manifest['sources_without_retained_raw_response'] = [
        dict(source=url, evidence_limit='No separate raw HTTP response retained in the day cache; '
             'this list does not imply a freshly re-fetched response.')
        for url in manifest['sources'] if url not in cached_urls]
    manifest['cache_integrity_checked_at_utc'] = datetime.now(timezone.utc).isoformat()
    save(source_path, manifest)

    path = ROOT / 'research/audit' / (DATE + '.json')
    audit = load(path)
    audit['status'] = 'content and local acceptance passed; publication tracked separately'
    audit['static_acceptance'] = dict(static, report=artifact(WORK / 'static-checks.json'),
        math_strict='passed after final formula changes: zero failures and zero warnings')
    inspected = ['fire3d-top-390.png', 'fire3d-pipeline-1440.png', 'fire3d-failure-1440.png',
                 'fire3d-inferred-1440.png', 'fire3d-compression-390.png',
                 'fire3d-coordinates-390.png', 'fire3d-recall-390.png',
                 'fire3d-capacity-390.png', 'fire3d-zoom-390.png', 'daily-390.png']
    audit['visual_acceptance'] = dict(status='passed', viewports=[360, 390, 1024, 1440],
        daily_viewports=[390, 1440], report=artifact(WORK / 'browser-checks.json'),
        checks=['image loading', 'Chinese/English pair layout', 'language switching',
                'table local scrolling', 'TOC navigation and toolbar clearance',
                'image zoom and native size', 'Escape and close button',
                'math rendering and clipping', 'document overflow', 'anchors and page errors'],
        screenshot_inspection='The named mobile and desktop screenshots were visually inspected; '
            'remaining screenshots are retained, not all pixels or every PDF page manually inspected.',
        manually_inspected=inspected,
        screenshots=[artifact(p) for p in sorted(WORK.glob('fire3d-*-390.png'))] +
                    [artifact(p) for p in sorted(WORK.glob('fire3d-*-1440.png'))] +
                    [artifact(p) for p in sorted(WORK.glob('daily-*.png'))],
        evidence_storage='Raw caches/PDF/screenshots stay local; published audit records hashes and results.')
    audit['quality_corrections'] = [
        'Only the new December 29 FIRE3D reader and independent longform are in revision scope.',
        'Twenty aligned Chinese-first English-paraphrase pairs, four nearby source crops, '
            'five equations and six tables; separate teaching notes, not a source full-text translation.',
        'A table-occluded chair and thin mug handle connect every representation and error path.',
        'Memory arithmetic was split into logical rows after a 360px clipping failure; '
            'the final four-viewport checks pass without clipping or reduced text size.',
        'Two numbered source equations are separated from three labelled teaching derivations.',
        'GT/inferred perception, matched-object denominators, nonuniform geometry rankings, '
            'small-object recall, millimeter errors and flow-budget limits are explicit.',
        'Complete research longform retained; no GPU, model reproduction or target transfer experiment run.']
    audit['paper_evidence_boundaries'] = [
        'Generated hidden shape/material is prior-conditioned, not independently measured instance truth.',
        'RGB-only input uses Pi3X geometry; camera/depth/instance errors propagate downstream.',
        'Batch object-index separation does not enforce contact, stability, articulation or sim-to-real validity.',
        'AEO AP improves while mask mIoU trails Boxer; real ShapeR geometry does not uniformly improve.',
        'Matched-object geometry excludes misses; small-object recall and end-to-end count must be checked.',
        'Equal flow GPU-hours exclude HC-VAE training; the uncompressed baseline was not converged.',
        'ScanNet++ scans lack true complete per-object geometry; aligned single-image scores have limited scope.',
        'Table A14 timing separates network and postprocessing, and twelve instances include background.',
        'Paper timings use an 80GB A100; released protocols are validated on a 96GB GPU.',
        'Code entry points and README were verified, but dependencies/weights have separate terms '
            'and no code was installed or executed.',
        'Author repository labels ICLR 2027; formal venue and publication month not independently verified.',
        'AI disclosure wording and Flux appearance editing leave an unresolved scope tension.',
        'All target-task ideas are unrun hypotheses; no success rates or novelty claims invented.']
    save(path, audit)
    print(json.dumps(dict(status='passed', cached_artifacts=len(manifest['cached_artifacts']),
                          screenshots=len(audit['visual_acceptance']['screenshots'])), ensure_ascii=False))


if __name__ == '__main__':
    main()
