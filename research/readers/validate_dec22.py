"""Run deterministic source, content, JSON, and artifact checks for Dec 22."""

from pathlib import Path
import hashlib
import json
import re
import sys
from datetime import datetime
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".work-2026-12-06/pydeps"))
from bs4 import BeautifulSoup


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


aris = load("research/aris/2026-12-22.json")
batch = load("data/daily_batches/2026-12-22.json")
reader_dir = ROOT / "docs/md/longform/2026-12/coda-reader"
reader_md = (reader_dir / "paper.md").read_text(encoding="utf-8")
reader_map = json.loads((reader_dir / "source_map.json").read_text(encoding="utf-8"))
reader_html = BeautifulSoup((ROOT / "docs/html/longform/2026-12/coda-reader.html").read_text(encoding="utf-8"), "html.parser")
daily_html = BeautifulSoup((ROOT / "docs/html/2026-12-22.html").read_text(encoding="utf-8"), "html.parser")
missing_daily_links = [link["href"] for link in daily_html.select("a[href]")
                       if not link["href"].startswith(("#", "http:", "https:", "mailto:"))
                       and not (ROOT / "docs/html" / link["href"]).is_file()]
anchor_ids = set(re.findall(r'<a id="([^"]+)"', reader_md))
mapped_ids = {item["id"] for item in reader_map["blocks"]}
missing_ids = sorted(mapped_ids - anchor_ids)
missing_assets = [asset for asset in re.findall(r"!\[[^]]*\]\(([^)]+)\)", reader_md)
                  if not (reader_dir / asset).is_file()]
missing_html_links = [link.get("href") for link in reader_html.select("a[href^='#']")
                      if not reader_html.find(id=link.get("href", "")[1:])]
missing_html_images = [image.get("src") for image in reader_html.select("img[src]")
                       if not (ROOT / "docs/html/longform/2026-12" / image["src"]).is_file()]
mapped_assets = [item.get("image_path") for key in ("figures", "tables") for item in reader_map.get(key, [])
                 if item.get("image_path")]
missing_mapped_assets = [asset for asset in mapped_assets if not (reader_dir / asset).is_file()]
display_equations = len(re.findall(r"(?m)^\$\$\s*$", reader_md)) // 2
equation_ids = {item["id"] for item in reader_map.get("equations", [])}
source_blocks = {item["id"]: item for item in reader_map["blocks"]}
pair_mismatches = []
for pair in reader_html.select(".bilingual"):
    block_id = pair.get("data-source-block")
    block = source_blocks.get(block_id, {})
    for selector, field in ((".chinese", "translation"), (".english", "english_paraphrase")):
        node = BeautifulSoup(str(pair.select_one(selector)), "html.parser")
        for label in node.select(".language-label"):
            label.decompose()
        if node.get_text(" ", strip=True) != block.get(field):
            pair_mismatches.append({"block_id": block_id, "field": field})
html_ids = Counter(node["id"] for node in reader_html.select("[id]"))
apple = next(item for item in batch["papers"] if item["arxiv"] == "2505.06182")
json_paths = [
    "data/daily_batches/2026-12-22.json", "data/daily_browse_notes.json",
    "data/daily_deep_read.json", "data/daily_longform_essays.json",
    "data/daily_paper_notes.json", "data/feed_history.json", "data/latest_papers.json",
    "data/monthly_deep_reads/2026-12.json", "research/aris/2026-12-22.json",
    "research/selection-log/2026-12-22.json", "research/evidence/2026-12-22/primary-sources.json",
    "research/audit/2026-12-22.json", "research/audit/2026-12-22-reader-revision.json",
]
parsed_json_paths = [path for path in json_paths if json.loads((ROOT / path).read_text(encoding="utf-8")) is not None]
download = ROOT / ".work-2026-12-22/download-cache/CODA-2609.25654v1.pdf"
verify = ROOT / ".work-2026-12-22/download-cache/verify-CODA-2609.25654v1.pdf"
storage = Path(r"C:\Users\华硕\Zotero\storage\IRJY5V7D\Son et al. - 2026 - CODA.pdf")
backup = ROOT / ".work-2026-12-22/zotero-backup/zotero.sqlite"
hashes = [hashlib.sha256(path.read_bytes()).hexdigest() for path in (download, verify, storage)]
backup_hash = hashlib.sha256(backup.read_bytes()).hexdigest()
paper_years = [datetime.strptime(item["first_public_date"], "%Y-%m-%d").year for item in batch["papers"]]
idea_counts = [len(item["ideas"]) for item in batch["papers"]]
result = {
    "papers": len(batch["papers"]),
    "deep_count": len(batch["deep_read"]),
    "browse_count": len(batch["browse"]),
    "all_first_public_years_2025_or_newer": all(year >= 2025 for year in paper_years),
    "ideas_per_paper": idea_counts,
    "all_papers_have_three_ideas": all(count >= 3 for count in idea_counts),
    "source_map_blocks": len(mapped_ids),
    "missing_source_anchors": missing_ids,
    "markdown_images": len(re.findall(r"!\[[^]]*\]\(([^)]+)\)", reader_md)),
    "missing_markdown_assets": missing_assets,
    "html_bilingual_pairs": len(reader_html.select(".bilingual")),
    "source_map_pair_mismatches": pair_mismatches,
    "duplicate_html_ids": sorted(key for key, count in html_ids.items() if count > 1),
    "english_pairs_labelled_as_paraphrase": "not original wording" in reader_md,
    "html_tables": len(reader_html.select("table")),
    "html_images": len(reader_html.select("figure img")),
    "missing_html_anchor_targets": missing_html_links,
    "missing_daily_html_links": missing_daily_links,
    "missing_html_images": missing_html_images,
    "missing_source_map_assets": missing_mapped_assets,
    "reader_has_mathjax": bool(reader_html.find("script", src=re.compile("mathjax"))),
    "mobile_css_breakpoints_present": bool(reader_html.find("style") and "@media(max-width:460px)" in reader_html.style.get_text()),
    "reader_has_chinese_mode": bool(reader_html.select_one('[data-mode="chinese"]')),
    "reader_has_image_dialog": bool(reader_html.select_one("#image-dialog")),
    "display_equation_blocks": display_equations,
    "equation_map_ids": sorted(equation_ids),
    "equation_anchors_all_mapped": {"E001", "E002"}.issubset(equation_ids) and {"E001", "E002"}.issubset(anchor_ids),
    "apple_first_public_metadata_consistent": apple["first_public_date"] == "2025-05-09" and apple["first_public_title"] == "Active Perception for Tactile Sensing: A Task-Agnostic Attention-Based Approach" and apple["version_date"] == "2026-05-11" and "v6" in apple["reading_version"] and apple["authors"] == ["Tim Schneider", "Cristiana de Farias", "Roberto Calandra", "Liming Chen", "Jan Peters"],
    "download_verify_storage_sha256": hashes,
    "all_pdf_hashes_equal": len(set(hashes)) == 1,
    "zotero_backup_sha256": backup_hash,
    "zotero_backup_matches_manifest": backup_hash == load(".work-2026-12-22/zotero.json")["backup_sha256"],
    "json_files_parsed": len(parsed_json_paths),
    "json_files_missing": sorted(set(json_paths) - set(parsed_json_paths)),
    "visual_browser_test": "not performed; browser unavailable",
}
print(json.dumps(result, ensure_ascii=False, indent=2))
assert result["papers"] == 6 and result["deep_count"] == 1 and result["browse_count"] == 5
assert result["all_first_public_years_2025_or_newer"] and result["all_papers_have_three_ideas"]
assert not missing_ids and not missing_assets and not missing_html_links and not missing_html_images
assert not missing_daily_links
assert not missing_mapped_assets and result["html_bilingual_pairs"] == 17 and result["html_tables"] == 5 and result["html_images"] == 5
assert not pair_mismatches and not result["duplicate_html_ids"]
assert display_equations == 2 and result["equation_anchors_all_mapped"]
assert result["english_pairs_labelled_as_paraphrase"] and result["apple_first_public_metadata_consistent"]
assert result["all_pdf_hashes_equal"] and result["zotero_backup_matches_manifest"]
assert result["mobile_css_breakpoints_present"] and not result["json_files_missing"]

for relative in ("research/audit/2026-12-22.json", "research/audit/2026-12-22-reader-revision.json"):
    audit_path = ROOT / relative
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    audit["static_validation"] = {
        "status": "passed",
        "checked_at": datetime.now().astimezone().isoformat(),
        "result": result,
        "scope": "JSON/asset/anchor/link/count/source-map/math-block presence and CSS breakpoint checks only; no browser layout or interaction result implied."
    }
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

batch["status"] = "year gate passed; source-grounded; transfer experiments unrun; static checks passed; visual acceptance recorded separately in audit"
(ROOT / "data/daily_batches/2026-12-22.json").write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
