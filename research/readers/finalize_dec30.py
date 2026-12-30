"""Record actual acceptance evidence for the December 30 update."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATE = '2026-12-30'
WORK = ROOT / ('.work-' + DATE)


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def artifact(path):
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    math = subprocess.run([sys.executable, '-X', 'utf8',
        str(Path.home() / '.codex/skills/nature-reader/scripts/validate_reader_math.py'),
        str(ROOT / 'docs/md/longform/2026-12/samvas-reader/paper.md'), '--source-map',
        str(ROOT / 'docs/md/longform/2026-12/samvas-reader/source_map.json'), '--strict', '--json'],
        check=True, capture_output=True, text=True, encoding='utf8')
    math_result = json.loads(math.stdout)
    assert math_result['ready'] and math_result['summary'] == {'fail': 0, 'warn': 0}
    save(WORK / 'math-checks.json', math_result)
    static, browser = load(WORK / 'static-checks.json'), load(WORK / 'browser-checks.json')
    assert static['status'] == 'passed'
    assert [r['width'] for r in browser['results']] == [360, 390, 1024, 1440]
    for result in browser['results']:
        assert result['documentWidth'] == result['width']
        assert result['pairs'] == 20 and result['aligned'] and result['math'] > 0
        assert not any(result[key] for key in ['duplicateIds', 'missingAnchors', 'mathErrors', 'clippedDisplayMath', 'errors'])
        assert all(item['loaded'] for item in result['images'])
        assert all(item['passed'] for item in result['tableScroll'])
        assert all(result[key] for key in ['chineseMode', 'bilingualRestored', 'toc', 'zoom', 'nativeZoom', 'escape', 'close'])
        assert result['width'] > 900 or result['mobileToc']
    assert [item['width'] for item in browser['daily']] == [390, 1440]
    assert all(item['documentWidth'] == item['width'] and not item['mathErrors'] for item in browser['daily'])
    path = ROOT / 'research/source-manifest' / (DATE + '.json')
    manifest = load(path)
    for cached in manifest['cached_artifacts']:
        actual = artifact(ROOT / cached['path'])
        assert actual['sha256'] == cached['sha256'] and actual['bytes'] == cached['bytes']
    manifest['sources'] = list(dict.fromkeys(manifest['sources'] + [a['source'] for a in manifest['cached_artifacts']]))
    cached_urls = {a['source'] for a in manifest['cached_artifacts']}
    manifest['sources_without_retained_raw_response'] = [dict(source=url,
        evidence_limit='No separate raw HTTP response retained in this day cache; not claimed freshly fetched.')
        for url in manifest['sources'] if url not in cached_urls]
    manifest['cache_integrity_checked_at_utc'] = datetime.now(timezone.utc).isoformat()
    save(path, manifest)
    path = ROOT / 'research/audit' / (DATE + '.json')
    audit = load(path)
    audit['status'] = 'content and local acceptance passed; publication tracked separately'
    audit['static_acceptance'] = dict(static, report=artifact(WORK / 'static-checks.json'),
        math_strict=artifact(WORK / 'math-checks.json'), math_status='zero failures and zero warnings',
        source_review=artifact(WORK / 'deep-review.json'))
    inspected = ['samvas-top-390.png', 'samvas-pipeline-1440.png', 'samvas-memory-390.png',
        'samvas-prompt-390.png', 'samvas-main-1440.png', 'samvas-ablation-390.png',
        'samvas-kitti-1440.png', 'samvas-zoom-390.png', 'samvas-loss-390.png', 'daily-390.png']
    audit['visual_acceptance'] = dict(status='passed', viewports=[360, 390, 1024, 1440], daily_viewports=[390, 1440],
        report=artifact(WORK / 'browser-checks.json'),
        checks=['image loading', 'aligned Chinese/English layout', 'language switching', 'local table scrolling',
            'TOC and toolbar clearance', 'zoom and native size', 'Escape and close', 'math and clipping', 'document overflow', 'anchors and errors'],
        screenshot_inspection='Named screenshots visually inspected; remaining screenshots retained, not every pixel manually reviewed.',
        manually_inspected=inspected, screenshots=[artifact(p) for p in sorted(WORK.glob('samvas-*-390.png'))] +
            [artifact(p) for p in sorted(WORK.glob('samvas-*-1440.png'))] + [artifact(p) for p in sorted(WORK.glob('daily-*.png'))],
        evidence_storage='Raw sources/PDF/screenshots retained locally; published audit records hashes and acceptance.')
    audit['quality_corrections'] = [
        'Only the new Dec30 SAMVAS reader and independent full research longform; no past-day rewrites claimed.',
        'Twenty Chinese-first English-paraphrase pairs, four nearby critical figure excerpts, eight source equations and seven text tables.',
        'Continuous occluded-car example explains representations, training supervision, feedback, missing evidence and failure triggers.',
        'Source CC BY-NC-ND 4.0 verified and corrected from an erroneous draft nonexclusive label before publication.',
        'Eq2 memory construction and Eq3 attention; original equation numbers retained despite pedagogical reordering.',
        'A real 360/390px check caught the loss-weight tuple clipping; weights were split into equivalent aligned rows without shrinking text or weakening checks.',
        'GT amodal initial box, unconditional first-frame retention, head/presence coupling and lack of motion prediction are explicit.',
        'Head-stage and filter-only marginal gains separated; nearest MOVI-D full baseline gain is 1.11pp; thresholds use no-SPP baseline.',
        'KITTI N/A means absent full annotation, not failed/empty prediction; suggested failures are not invented source results.',
        'Complete 2D mask is separated from hidden appearance, visible geometry and full 3D instance recovery.',
        'Full research longform retained; no GPU/model execution, target experiments or fabricated success probabilities.']
    audit['paper_evidence_boundaries'] = [
        'Video 2D amodal masks only, no metric 3D, hidden RGB or mesh output.',
        'GT full-mask first box supplies hidden extent; deployment visible boxes require separate evaluation.',
        'Presence handling replacement, new head and its supervision are bundled in the head ablation.',
        'Visibility is area fraction, not independent identity information or calibrated uncertainty.',
        'Predicted IoU and visibility share model errors; first memory bypasses both gates.',
        'SPP uses prior predicted-mask extrema without explicit motion; empty-mask and logit details unverified.',
        'Full/occ annotated-frame aggregation and empty occult region handling not fully reported.',
        'Cross-method auxiliary inputs, backbones and budgets differ; one seed only.',
        'No reported FPS, wall clock, peak memory, training hours or multiseed significance.',
        'Trainable parameter savings do not establish equal inference speed or total model size.',
        'Official SAMVAS implementation/weights and formal venue month not verified; source SAM2 openness is not equivalent.',
        'All transfer claims and ideas remain unrun hypotheses; novelty not exhaustively established.',
        'COGS max-reward policy-ordering argument depends on policy-invariant failure subcredit; counterexample is our analysis, not new empirical result.']
    save(path, audit)
    print(json.dumps(dict(status='passed', cached_artifacts=len(manifest['cached_artifacts']), screenshots=len(audit['visual_acceptance']['screenshots'])), ensure_ascii=False))


if __name__ == '__main__':
    main()
