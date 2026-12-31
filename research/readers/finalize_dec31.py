"""Record actual acceptance evidence for the December 31 update."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATE = '2026-12-31'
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
        str(ROOT / 'docs/md/longform/2026-12/slalom-reader/paper.md'), '--source-map',
        str(ROOT / 'docs/md/longform/2026-12/slalom-reader/source_map.json'), '--strict', '--json'],
        check=True, capture_output=True, text=True, encoding='utf8')
    math_result = json.loads(math.stdout)
    assert math_result['ready'] and math_result['summary'] == {'fail': 0, 'warn': 0}
    save(WORK / 'math-checks.json', math_result)
    static, browser = load(WORK / 'static-checks.json'), load(WORK / 'browser-checks.json')
    assert static['status'] == 'passed'
    assert [r['width'] for r in browser['results']] == [360, 390, 1024, 1440]
    for result in browser['results']:
        assert result['documentWidth'] == result['width']
        assert result['pairs'] == 25 and result['aligned'] and result['math'] > 0
        assert not any(result[key] for key in [
            'duplicateIds', 'missingAnchors', 'mathErrors', 'clippedDisplayMath', 'errors'])
        assert len(result['images']) == 5 and all(item['loaded'] for item in result['images'])
        assert len(result['tableScroll']) == 8 and all(item['passed'] for item in result['tableScroll'])
        assert all(result[key] for key in [
            'chineseMode', 'bilingualRestored', 'toc', 'zoom', 'nativeZoom', 'escape', 'close'])
        assert result['width'] > 900 or result['mobileToc']
    assert [item['width'] for item in browser['daily']] == [390, 1440]
    assert all(item['documentWidth'] == item['width'] and not item['mathErrors']
               for item in browser['daily'])
    path = ROOT / 'research/source-manifest' / (DATE + '.json')
    manifest = load(path)
    assert len(manifest['cached_artifacts']) == 15
    for cached in manifest['cached_artifacts']:
        actual = artifact(ROOT / cached['path'])
        assert actual['sha256'] == cached['sha256'] and actual['bytes'] == cached['bytes']
    manifest['sources'] = list(dict.fromkeys(
        manifest['sources'] + [a['source'] for a in manifest['cached_artifacts']]))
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
    inspected = ['slalom-top-390.png', 'slalom-pipeline-1440.png',
        'slalom-covariance-390.png', 'slalom-graph-390.png', 'slalom-main-1440.png',
        'slalom-ablation-390.png', 'slalom-training-390.png',
        'slalom-failure-detail-1440.png', 'slalom-failure-390.png',
        'slalom-zoom-390.png', 'slalom-diagnostic-1440.png',
        'daily-390.png', 'daily-1440.png']
    screenshots = sorted(WORK.glob('slalom-*-390.png')) + sorted(WORK.glob('slalom-*-1440.png'))
    screenshots += sorted(WORK.glob('daily-*.png'))
    assert all((WORK / name).is_file() for name in inspected)
    audit['visual_acceptance'] = dict(status='passed', viewports=[360, 390, 1024, 1440],
        daily_viewports=[390, 1440], report=artifact(WORK / 'browser-checks.json'),
        checks=['image loading', 'aligned Chinese/English layout', 'language switching',
            'local table scrolling', 'TOC and toolbar clearance', 'zoom and native size',
            'Escape and close', 'math and clipping', 'document overflow', 'anchors and errors'],
        screenshot_inspection='Named screenshots visually inspected; remaining screenshots retained, not every pixel manually reviewed.',
        manually_inspected=inspected, screenshots=[artifact(p) for p in screenshots],
        evidence_storage='Raw sources/PDF/screenshots retained locally; published audit records hashes and acceptance.')
    audit['quality_corrections'] = [
        'Only the new Dec31 SLALOM reader and independent full research essay; no historical rewrites claimed.',
        'Twenty-five Chinese-first English-paraphrase pairs (twenty prose and five captions), six source equations and eight text tables.',
        'A continuous partly visible chair / leaving view / rediscovery example connects representation, supervision, association, optimization and failures.',
        'Five nearby figure excerpts include a detail crop of the same failure figure, not five independent experiments; CC BY 4.0 verified.',
        'Missing blank lines initially suppressed three Markdown tables; all eight tables now render and have T001-T008 anchors.',
        'Real 360px browser checks caught Eq2 and Eq6 clipping; equivalent aligned rows fixed it without shrinking text or weakening acceptance.',
        'Fixed rho=1.7m is not per-window GT scale; category semantics are not instance identity; 24 box parameterizations are not 24 physical symmetries.',
        'Training losses and inference factor-graph fitting are separated; Eq5 corner normalization and Eq6 covariance have explicitly hypothetical worked examples.',
        'AP and AR are reported together, ScanNet high-IoU shortcomings retained, and GT-camera/window-Sim3 oracle results separated.',
        'No-refinement uses fixed full-model tracks; all-tracks improves AP/AR, exposing compactness/recall tradeoffs; training ablations use a different budget.',
        'Complete 2D masks, hidden appearance, visible geometry and complete 3D shapes remain separate target problems.',
        'Full independent research essay retained; all ideas/transfers unrun, no GPU/model execution or invented success probabilities.']
    audit['paper_evidence_boundaries'] = [
        'RGB-only static indoor streaming output is cameras, persistent identity, semantics and amodal oriented cuboids; no mesh, hidden surface, texture or fine full mask.',
        'Official SLALOM implementation/weights links and formal venue/publication month were not verified; code-priority shortfall disclosed.',
        'Sixteen-page PDF and v1 HTML were inspected; p12 duplicated association prose is not independent evidence.',
        'ScanNet instance-point AABBs are not independently measured full hidden-shape ground truth.',
        'Figure3 background GT point clouds are visualization, not a predicted detailed surface.',
        'Shared systematic errors, category confusion and one-to-one identity mismatches can reinforce incorrect graph constraints.',
        'Support from three frames is a heuristic, not calibrated probability or three independent observations.',
        'Gaussian factors have no robust kernels/size priors in the reported setup; representative viewpoints and full support history serve different roles.',
        'Main map SE3 alignment preserves scale; GT-camera per-window Sim3 oracle is not deployable performance.',
        'Fixed-track Table3 ablations do not establish end-to-end changed association behavior; all-tracks recall/precision gains remain explicit.',
        'Table4 uses 50k steps, two H100s and batch24 rather than the full-model 100k/four-H100/batch48 setting.',
        'Table7 oracles are coupled rather than additive error decomposition; Table8 window variants use different checkpoints.',
        'Reported 16FPS is H100 network/map with parallel CPU graph processing, not a local benchmark.',
        'Related VGGT-Det/VGGT-Omega/VGGT-SLAM2 metadata was reviewed at abstract level, not claimed as full-text review.',
        'Contact-sensing policy is MAP-heuristic rather than explicit information gain; replayed real-robot ablations do not establish online policy causality.',
        'BayesianNBV semantic result is view count for discovering parts on eighty shapes, not amodal-mask IoU or full hidden-shape recovery.',
        'Grouped conformal summary coverage is not full-shape coverage; approximate SO3 alignment is not full SE3 registration; certified combinatorial objective is not true identity.',
        'All transfers/ideas are unrun research hypotheses; novelty search is not exhaustive; no fabricated empirical success rates.']
    save(path, audit)
    print(json.dumps(dict(status='passed', cached_artifacts=len(manifest['cached_artifacts']),
        screenshots=len(screenshots), manually_inspected=len(inspected)), ensure_ascii=False))


if __name__ == '__main__':
    main()
