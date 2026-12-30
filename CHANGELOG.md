# BRANDINGOAL 3.0.1

Added the public guide and dark mode logo. Set American English (en-US) as the default for deliverables, project templates, and evaluation cases. Explicit language requests still take precedence.

# BRANDINGOAL 3.0.0

Consolidated upgrade from 2.0.0. Added document inspections, accessible proofing, placement registry, export profiles, verified packaging and evaluation suites.

## Included 2.3 scope
Brand discovery, competitor analysis, visual sampling, tokens, licensed type and art direction.

## Included 2.2 scope
Intent routing, tool contracts, localized revisions, project state and behavioral scoring.

## Included 2.1 scope
File failure isolation, dependency checks, untrusted inputs, schema validation and human reviews bound to exact bytes. Old manifests can be audited but require renewed evidence for READY. Legacy CLI preserved. Reports use new filenames to prevent accidental overwrites.

# BRANDINGOAL 2.0.0

Renamed brandkit-design. Added English defaults, localization, identity assets, reference research, licensing checks, document workflows, screen layouts and ICO inspection.

# brandkit-design 1.3.0

Added a required composition feasibility review to image asset readiness: exact canvas and safe areas, longest-copy fit, alignment, balanced breathing room, and deliberate full-bleed or surround behavior. The audit now keeps READY blocked until a dated human composition review passes. The guidance remains project-specific and does not store brand rules in the skill.

# brandkit-design 1.2.1

Fixed two readiness false positives: an alpha channel no longer counts as proof that the surrounding background is clean and transparent, and specification dates must be valid ISO dates no more than 30 days old. A human background review is now explicitly required for transparent assets. The skill guide and quality-control config document these gates.

# brandkit-design 1.2.0
Added the skill-owned `scripts/brandkit.py` entrypoint and `config/quality-control.json`. The audit command reads a project asset manifest, verifies actual image format, dimensions, aspect ratio, file-size limit, transparency, and SVG vector-source conditions, and reports `READY`, `NEEDS_CORRECTION`, or `UNVERIFIED` without writing helper scripts to project folders. Readiness requires current placement evidence and human visual review; a secondary working specification additionally requires a passing platform preview. No project assets were changed.
