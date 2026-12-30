# Evidence and delivery

Use Python 3.12 from the skill root. A local runtime in ~/.agents/brandingoal-runtime is recognized. On other machines use a dedicated virtual environment and python -m pip install -r requirements.txt. Optional resvg_py, fontTools and an office renderer support manual proofs. Never install during routine QA without authorization.

    python scripts/brandingoal.py doctor
    python scripts/brandingoal.py check
    python scripts/brandingoal.py validate brand-project brand-project.json
    python scripts/brandingoal.py validate brand-tokens brand-tokens.json
    python scripts/brandingoal.py validate asset-manifest manifest.json
    python scripts/brandingoal.py inspect logo.png
    python scripts/brandingoal.py contrast 191635 BFFF46
    python scripts/brandingoal.py compare approved.png final.png
    python scripts/brandingoal.py audit manifest.json --report qa-v1.json
    python scripts/brandingoal.py package delivery delivery.zip --report inventory.json

Use fresh output paths outside the source directory. Exit 2 indicates a blocked invocation, 1 a failed check or correction. Read overall_readiness even on exit 0. Inspect returns metadata and SHA-256. It cannot certify content or rights. Compare covers bytes and first raster frame only. Inspect each GIF frame and ICO size separately. For SVG check actual paths and render, then audit the raster proof. SVG pixel size and alpha remain UNVERIFIED.

Use assets/templates/asset-manifest.json and schemas/asset-manifest.schema.json. Paths are relative to the manifest. Provide exact format, dimensions_px, aspect_ratio, max_bytes and transparent_background for images. Declare ICO largest dimensions and ico_sizes. Unknown limits stay unverified. For media with platform requirements provide platform, placement and specification with matching platform and placement, source_url, source_type (official or secondary), checked_at (UTC YYYY-MM-DD within 30 days) and verified true only after checking the source contents. Secondary evidence requires platform_preview. Keep safe area, crop, scope and source notes. No guessed URL or assumed preview.

DRAFT is project work in progress. TECHNICALLY_VALID describes automated checks only. VISUALLY_APPROVED is a separate declaration. READY requires all applicable checks. For visual_review and composition_review, record status PASS only after a real human inspected the exact export. Require reviewer, reviewer_type human, checked_at and reviewed_sha256 from inspect. Record model checks as model. For composition_review.checks use every key in config/quality-control.json composition_preflight.required_checks. For transparency include transparent_background_review after exterior inspection on light and dark fields. For platform_preview use the same review schema. Any FAIL requires correction. Missing, future or stale approvals remain UNVERIFIED. Declarations do not authenticate a reviewer. Never synthesize an approval. Validate individual reviews with validate review.

For PDF and Office provide format and optional units (pages, DOCX paragraphs including tables, sheets or slides). Require visual_review, composition_review and document_review with checks from document_checks. Inspect every rendered page, sheet and slide. Resolve external link or active content warnings separately. Static checks are partial. Keep copies with unresolved flags unverified. Track a separate brand, accessibility, copy and licensing decision.

Before package, reconcile approved files with the intended delivery list and remove unrelated variants from staging. Regenerate affected previews, source, exports and manifest together. Package verifies source inventory, CRC, sizes and SHA-256. Compare inventory hashes to the audit and inspect the final candidate from the archive. Never interpret packaging as approval. For regression scoring see ../../evals/README.md.
