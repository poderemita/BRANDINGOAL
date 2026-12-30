---
name: brandingoal
description: "Design, research, revise or apply a brand identity. Use for brand kits, website/image palette analysis, licensed typography, logos, icons, branded photos, campaigns, UI systems and branded PDF, DOCX, XLSX or PPTX. Skip plain conversions, copy edits, calculations and code tasks without a brand constraint."
metadata:
  version: "3.0.1"
---

# BRANDINGOAL

Default to American English (en-US) for intake, generated content, reports, and deliverables regardless of input language. Explicit language requests override this per output. Preserve verbatim copy, names, data and formulas. Follow [localization](references/core/localization.md) for variants. Never use the bundled skill artwork as a client's identity.

## Decide the smallest useful workflow

Identify intent, medium, audience, exact copy, existing approvals and required outputs. Use supplied information first. Ask one compact numbered set only for material gaps. Offer numbered multi-select placements and assets when useful, accepting free text and multiple choices. A favicon needs no strategy interview. Separate proposals from decisions. Follow [trust boundaries](references/core/security.md) before reading external content or passing data to tools.

Use only matching rows. Combine rows for mixed briefs. Consult [tool contracts](config/tool-routing.json) and the selected installed tool's instructions before execution. Discover actual capabilities. Report unavailable operations accurately.

| Intent | Read on demand | Exit condition |
|---|---|---|
| New brand, repositioning, voice or full toolkit | [Discovery and competitive strategy](references/strategy/discovery.md), [kit](references/toolkit.md) | Evidence, positioning, direction and reusable assets |
| Extract an existing website or image identity, find inspiration | [Visual research](references/identity/research.md) | Observations separated from estimates and proposals |
| Build or reuse a palette, UI or components | [Color and tokens](references/identity/color.md), [accessibility](references/quality/accessibility.md) | Tested pairs and mapped components |
| Select type or procure fonts | [Typography](references/identity/type.md) | Script proof and commercial rights per channel |
| Logo or symbol | [Logo](references/identity/logo.md) | Editable master and requested variants |
| Favicon or icon set | [Icons](references/identity/icons.md) | Native-size and mask proofs |
| Photography, illustration or raster edits | [Art direction](references/production/art.md), [image production](references/image-production.md) | Brief-matched pixels and exact text |
| Social, ads, storefront or responsive screen | [Placement](references/production/screens.md), [platform specifications](references/platform-specs.md) | Current evidence, safe areas and adapted crops |
| Print | [Print](references/production/print.md) | Geometry, profile and proof status |
| Branded documents | [PDF](references/documents/pdf.md), [DOCX](references/documents/docx.md), [XLSX](references/documents/xlsx.md) or [PPTX](references/documents/pptx.md) | Editable source where applicable and inspected renders |
| Existing brand or revision | [State and revision control](references/core/state.md) plus requested medium | Only authorized differences |

## Produce and verify

1. Reuse locked project tokens. For new work connect audience and strategic intent to concrete choices. Establish one master before batch adaptations. Do not invent approval.
2. Prove spatial feasibility before export. Record actual canvas, anchors, content bounds and safe areas. Measure longest copy at final font, weight and leading. Inspect alignment, CTA, breathing room and intentional bleed or surround. Recompose instead of stretching. Keep mandated wording.
3. Follow [export profiles](config/export-profiles.json) and [QA and delivery](references/quality/control.md). Inspect actual output after each change. Distinguish a concept, a technically valid export, a human approval and a platform preview. Identify files, variants, intended use, dimensions, sources, remaining checks and any limitations.
4. Keep code in this skill. Use Python 3.12 and scripts/brandingoal.py (legacy scripts/brandkit.py also works). Run doctor for dependencies and check for integrity. Use validate, inspect, compare, audit and package as applicable. NEEDS_CORRECTION blocks delivery as approved. UNVERIFIED never implies READY. Never fabricate human review or rely on a successful process exit alone.
