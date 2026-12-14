"""Verify preservation and record the completed reader revision."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from build_readers import DATE, ROOT, MONTH, OUTPUT, WORK, SLUGS, sha, save_json, BeautifulSoup

BASE_COMMIT = "02d5decec119781ce257ef688142df710f5a3438"
PDFS = {
    "observation-conditioned-latent-energy": ".work-2026-12-06/download-cache/Observation-Conditioned-Latent-Energy-Priors-2609.03694v1.pdf",
    "omnilatent": ".work-2026-12-07/download-cache/OmniLatent-2611.09055v1.pdf",
    "sscb": ".work-2026-12-08/download-cache/SSCB-2605.18655v1.pdf",
    "amodalmate": ".work-2026-12-09/download-cache/AmodalMate-2612.10420v1.pdf",
}


def original_text(relative):
    result = subprocess.run(
        ["git", "show", f"{BASE_COMMIT}:{relative}"], cwd=ROOT,
        check=True, capture_output=True,
    )
    return result.stdout.decode("utf-8")


def prose_fingerprint(text):
    text = re.sub(r"<!-- teaching-guide:start -->[\s\S]*?<!-- teaching-guide:end -->", "", text)
    text = re.sub(r"<!-- worked-example:start -->[\s\S]*?<!-- worked-example:end -->", "", text)
    text = re.sub(r"<!-- nearby-lesson:start -->[\s\S]*?<!-- nearby-lesson:end -->", "", text)
    text = re.sub(r"\$\$[\s\S]*?\$\$", " DISPLAY_EQUATION ", text)
    return hashlib.sha256(re.sub(r"\s+", " ", text).strip().encode("utf-8")).hexdigest()


def validate_local_links(path):
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    missing = []
    for tag in soup.find_all(["a", "img"]):
        value = tag.get("href" if tag.name == "a" else "src", "")
        if not value or value.startswith(("#", "https:", "http:", "mailto:", "data:")):
            continue
        target = path.parent / unquote(urlsplit(value).path)
        if not target.exists():
            missing.append(value)
    assert not missing, (path, missing)
    return {"status": "passed", "checked": len(soup.find_all(["a", "img"]))}


def main():
    baseline = json.loads((WORK / "baseline.json").read_text(encoding="utf-8"))
    builds = json.loads((WORK / "build-results.json").read_text(encoding="utf-8"))
    layout = json.loads((WORK / "layout-validation.json").read_text(encoding="utf-8"))
    assert layout["status"] == "passed" and len(layout["results"]) == 16
    papers = []
    math_results = {}
    link_results = {}
    validator = Path.home() / ".codex/skills/nature-reader/scripts/validate_reader_math.py"
    for slug in SLUGS:
        relative = f"docs/md/longform/2026-12/{slug}-reader"
        folder = ROOT / relative
        current_map = json.loads((folder / "source_map.json").read_text(encoding="utf-8"))
        before_map = json.loads(original_text(f"{relative}/source_map.json"))
        previous_revision = before_map.get("teaching_revision")
        if previous_revision and previous_revision.get("date") != DATE:
            history = current_map.setdefault("teaching_revision_history", [])
            if previous_revision not in history:
                history.append(previous_revision)
        if (folder / "worked_example.md").read_text(encoding="utf-8") == original_text(
            f"{relative}/worked_example.md"
        ):
            current_map["worked_example"] = before_map["worked_example"]
        save_json(folder / "source_map.json", current_map)
        assert current_map["blocks"] == before_map["blocks"], slug
        assert current_map["tables"] == before_map["tables"], slug
        assert current_map["glossary"] == before_map["glossary"], slug
        for equation in before_map["equations"]:
            updated = next(item for item in current_map["equations"] if item["id"] == equation["id"])
            assert all(updated[key] == value for key, value in equation.items()
                       if key != "reader_layout_note"), (slug, equation["id"])
        for figure in before_map["figures"]:
            updated = next(item for item in current_map["figures"] if item["id"] == figure["id"])
            assert all(updated[key] == value for key, value in figure.items()), (slug, figure["id"])
        old_reader = original_text(f"{relative}/paper.md")
        reader = (folder / "paper.md").read_text(encoding="utf-8")
        assert prose_fingerprint(old_reader) == prose_fingerprint(reader), slug
        assert sha(MONTH / f"{slug}.md") == baseline[slug]["research_longform_sha256"]
        assert sha(ROOT / PDFS[slug]) == current_map["paper"]["sha256"]
        result = subprocess.run(
            [sys.executable, str(validator), str(folder / "paper.md"),
             "--source-map", str(folder / "source_map.json"), "--strict", "--json"],
            capture_output=True, text=True, encoding="utf-8",
        )
        math_results[slug] = json.loads(result.stdout)
        assert result.returncode == 0 and math_results[slug]["ready"], result.stdout
        html_path = OUTPUT / f"{slug}-reader.html"
        link_results[slug] = validate_local_links(html_path)
        papers.append({
            "slug": slug,
            "title": current_map["paper"]["title"],
            "reading_date": {"observation-conditioned-latent-energy": "2026-12-06",
                             "omnilatent": "2026-12-07", "sscb": "2026-12-08",
                             "amodalmate": "2026-12-09"}[slug],
            "source_pdf_sha256": current_map["paper"]["sha256"],
            "source_units_preserved": len(current_map["blocks"]),
            "source_blocks_tables_glossary_and_canonical_equations_unchanged": True,
            "existing_reader_prose_preserved_outside_explicit_teaching_regions": True,
            "research_longform_sha256_unchanged": baseline[slug]["research_longform_sha256"],
            "reader_sha256": sha(folder / "paper.md"),
            "html_sha256": sha(html_path),
            "source_map_sha256": sha(folder / "source_map.json"),
            "new_nearby_teaching_sections": [
                {"id": section["id"], "characters": len(section["markdown"]),
                 "source_refs": section["source_refs"]}
                for section in current_map["nearby_teaching_blocks"]
            ],
            **builds[slug],
        })

    link_results["index"] = validate_local_links(ROOT / "docs/index.html")
    monthly_path = ROOT / "data/monthly_deep_reads/2026-12.json"
    monthly = json.loads(monthly_path.read_text(encoding="utf-8"))
    for entry in monthly["deep_reads"]:
        slug = entry["slug"]
        if slug not in SLUGS:
            continue
        previous = entry.get("reader_revision")
        if previous and previous["date"] != DATE:
            history = entry.setdefault("reader_revision_history", [])
            if previous not in history:
                history.append(previous)
        paper = next(item for item in papers if item["slug"] == slug)
        entry["reader_revision"] = {
            "date": DATE,
            "html": f"docs/html/longform/2026-12/{slug}-reader.html",
            "markdown": f"docs/md/longform/2026-12/{slug}-reader/paper.md",
            "guide": f"docs/md/longform/2026-12/{slug}-reader/paper.md#guide-start",
            "worked_example": f"docs/md/longform/2026-12/{slug}-reader/worked_example.md",
            "audit": f"research/audit/{DATE}-reader-revision.json",
            "source_units": paper["source_units_preserved"],
            "bilingual_pairs_including_teaching_and_captions": paper["bilingual_pairs"],
            "rendered_images_including_repeated_guided_figures": paper["images"],
            "html_text_tables": paper["tables"],
            "equations": len(json.loads((MONTH / f"{slug}-reader/source_map.json").read_text(encoding="utf-8"))["equations"]),
            "reason": "Expanded difficult points beside their source equations, figures and tables: conditional-energy training, internal part geometry, coverage probabilities and ablation denominators; aligned bilingual explanations and explicit unrun transfer hypotheses",
            "mode": "full licensed bilingual source text plus teaching guide" if slug != "amodalmate" else "independently written bilingual explanatory companion",
            "new_experiments_run": False,
        }
    save_json(monthly_path, monthly)
    latest_revision = next(entry["reader_revision"] for entry in monthly["deep_reads"]
                           if entry["slug"] == "amodalmate")
    for relative, key in [
        ("data/daily_deep_read.json", "paper"),
        ("data/daily_longform_essays.json", "essays"),
    ]:
        path = ROOT / relative
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data[key] if isinstance(data[key], list) else [data[key]]
        for entry in entries:
            if entry.get("slug") != "amodalmate":
                continue
            previous = entry.get("reader_revision")
            if previous and previous.get("date") != DATE:
                history = entry.setdefault("reader_revision_history", [])
                if previous not in history:
                    history.append(previous)
            entry["reader_revision"] = latest_revision
        save_json(path, data)

    screenshots = [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path)}
        for path in sorted(WORK.glob("*.png"))
    ]
    inspection_path = WORK / "visual-inspection.json"
    inspection = json.loads(inspection_path.read_text(encoding="utf-8"))
    assert inspection["status"] == "passed"
    inspected = inspection["screenshots"]
    for name in inspected:
        assert (WORK / name).exists(), name
    audit = {
        "date": DATE,
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "scope": "Expand difficult source-adjacent explanations in four existing illustrated bilingual readers for reading dates 2026-12-06 through 2026-12-09; correct the OmniLatent part-geometry explanation and clarify training, probability and experimental evidence",
        "base_commit": BASE_COMMIT,
        "papers": papers,
        "improvements": [
            "Conditional-energy training separated from test-time fitting; gradient sign and scalar update checked, and two mismatch objectives explained",
            "OmniLatent corrected to include missing and internal part geometry; holistic outer shape, per-part masks, anchored tokens and completion capacity distinguished",
            "SSCB population risk separated from calibration randomness; fixed-set zero-failure binomial bounds and SURE expectation versus threshold events explained",
            "AmodalMate Table 2 converted to explicit shared-cohort counts; local edits, rollback, collision score and common-completion geometry subset distinguished",
            "Four substantial bilingual teaching sections inserted beside the relevant source material, each linked from the contents",
            "Source facts, independent interpretation, hypothetical arithmetic and unrun target experiments explicitly separated",
            "Existing worked examples, teaching illustrations, source figures, canonical equations and independent research longforms retained",
            "Source maps, revision histories, extraction notes and index descriptions synchronized",
            "Fresh desktop/mobile layout, formula, image, language-mode, contents and zoom interaction validation",
        ],
        "evidence_boundaries": {
            "reused_local_source_pdfs_with_matching_hashes": True,
            "fresh_online_metadata_or_code_verification": False,
            "new_zotero_import_or_database_modification": False,
            "new_paper_selection": False,
            "new_model_training_inference_or_gpu_jobs": False,
            "sscb_equation_7_original_normalization_discrepancy_preserved": True,
            "manual_review": "Relevant local PDF pages reviewed for training, internal geometry, probability and experimental protocols; new arithmetic and bilingual paragraph alignment reviewed. Original mapped source units and reader prose outside explicit teaching regions verified unchanged. Prior extraction caveats remain in each translation_notes.md.",
            "prior_revision": "research/audit/2026-12-13-reader-revision.json",
            "unrelated_worktree_changes": "The standalone SSCB and AmodalMate guide.md files were already absent during the continued revision; these deletions are excluded from the commit. Their revised teaching content is maintained in paper.md, and the builder follows the source-map embedded-guide reference.",
        },
        "validation": {
            "math": math_results,
            "local_links": link_results,
            "layout": layout,
            "screenshots": screenshots,
            "visually_inspected_screenshots": inspected,
            "visual_inspection_notes": inspection["notes"],
        },
        "git_delivery": {"status": "pending_commit_and_push"},
    }
    audit_path = ROOT / f"research/audit/{DATE}-reader-revision.json"
    if audit_path.exists():
        previous = json.loads(audit_path.read_text(encoding="utf-8"))
        audit["git_delivery"] = previous.get("git_delivery", audit["git_delivery"])
    save_json(audit_path, audit)
    print(json.dumps({
        "status": "passed", "papers": len(papers), "viewports": len(layout["results"]),
        "screenshots": len(screenshots), "source_preservation": True,
        "math": "all four strict checks passed", "local_links": "passed",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
