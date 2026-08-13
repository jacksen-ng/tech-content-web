"""CLI entry: read raw-blogs from object storage, extract features, aggregate, narrate, write report.

Designed to run inside the existing `backend/Dockerfile` image so the
host's Python environment stays clean. The `scripts/analyze.sh`
wrapper at the repo root takes care of `docker build` + `docker run`
with the right bind mounts and env vars; this module is the in-container
entry point invoked by `python -m pipelines.rebuild_knowledge`.

Exits non-zero only on fatal errors (e.g. object-store auth missing). A failed
Gemini narrative call does not fail the run — the corresponding section
will say "(narrative not generated)" so the user can still see the
deterministic structural numbers and re-run later with a working key.
"""

import argparse
import logging
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from analyzer import aggregator, extractor, narrator, reporter, style_export
from analyzer import deep_dive as deep_dive_module
from analyzer import storage as analyzer_storage
from core.logging import setup_logging
from library.publishers import display_name_for

log = logging.getLogger(__name__)

JST = timezone(timedelta(hours=9))


def main(argv: list[str] | None = None) -> int:
    setup_logging()
    args = _parse_args(argv)

    out_dir = Path(args.out)
    log.info(f"output dir: {out_dir.resolve()}")

    posts = analyzer_storage.load_all_posts()
    if not posts:
        log.error("no posts loaded from object storage; aborting")
        return 1

    log.info(f"extracting BlogFeatures for {len(posts)} posts...")
    features = [extractor.extract(p) for p in posts]
    vibe_count = sum(1 for f in features if f.is_vibe_coding)
    log.info(f"vibe-coding-flagged posts: {vibe_count} of {len(features)}")

    log.info("aggregating per-publisher and per-source profiles...")
    agg = aggregator.aggregate(features)

    log.info("generating narratives via Gemini...")
    narratives = narrator.generate_all(agg["publishers"], agg["vibe_coding"])

    generated_at = datetime.now(JST)
    log.info("rendering report markdown...")
    report_md = reporter.render(
        publisher_profiles=agg["publishers"],
        source_profiles=agg["sources"],
        vibe_pool=agg["vibe_coding"],
        narratives=narratives,
        generated_at=generated_at,
    )

    report_path, features_path = analyzer_storage.write_report(
        out_dir=out_dir,
        report_md=report_md,
        features=features,
        generated_at=generated_at,
    )
    log.info(f"done. report at {report_path}, features at {features_path}")

    publisher_features: dict[str, list] = {p: [] for p in aggregator.PUBLISHER_ORDER}
    for f in features:
        pub = aggregator.PUBLISHER_MAP.get(f.source)
        if pub:
            publisher_features[pub].append(f)

    log.info("generating per-publisher deep-dive reports...")
    for pub_name, pub_feats in publisher_features.items():
        if not pub_feats:
            continue
        pub_profile = agg["publishers"][pub_name]
        log.info(f"  deep-dive: {pub_name} ({len(pub_feats)} posts)...")
        dd = deep_dive_module.build_deep_dive(pub_name, pub_feats)
        dd_narratives = narrator.generate_publisher_deep_dive(pub_name, pub_profile, dd)
        pub_report_md = reporter.render_publisher_report(
            publisher=pub_name,
            profile=pub_profile,
            deep_dive=dd,
            narratives=dd_narratives,
            generated_at=generated_at,
        )
        slug = pub_name.lower().replace(" ", "-")
        analyzer_storage.write_publisher_report(
            out_dir=out_dir,
            publisher_slug=slug,
            report_md=pub_report_md,
            generated_at=generated_at,
        )

        style_payload = style_export.serialize_style_profile(
            publisher=slug,
            publisher_display=display_name_for(slug),
            profile=pub_profile,
            deep_dive=dd,
            features=pub_feats,
            generated_at=generated_at,
        )
        analyzer_storage.write_style_profile(
            out_dir=out_dir,
            publisher_slug=slug,
            profile_json=style_payload,
            generated_at=generated_at,
        )

    log.info("all reports written.")
    return 0


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read scraped raw-blogs from object storage and emit an analysis report.",
    )
    parser.add_argument(
        "--out",
        default="/app/reports",
        help="Output directory (default: /app/reports — typically bind-mounted to the host's ./reports/)",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    sys.exit(main())
