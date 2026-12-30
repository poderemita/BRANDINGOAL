# Image generation and professional asset review

Read this reference when generating or editing a brand image. Use the built-in image-generation tool available in the current host unless the user explicitly chooses another workflow. Default to American English (en-US) for intake, generated content, reports, and deliverables unless the user requests another language; exact in-image copy stays exactly as supplied.

## Match the method to the asset

| Request | Preferred production path |
|---|---|
| Photorealistic shoot, editorial portrait, product photo, cinematic scene, illustration, campaign key visual | Generate a raster image with the built-in image tool. Describe the visual as an actual photograph when realism is intended, or as concept art when a drawn/rendered look is intended. |
| Simple geometric logo or icon that must scale cleanly or be editable | Author a clean SVG directly when the design can be expressed as inspected vector shapes and the deliverable is within scope. Set a `viewBox`, use explicit shapes/colors, avoid embedded raster images, then render and inspect at the target icon sizes. Generate bitmap concepts only as a direction aid. |
| Detailed illustrated mark or textured/emblem concept | Generate a raster concept. If the user needs a final scalable logo, use an available vector editor or redraw/trace it as vector and inspect its geometry and text separately. If no vector creation/rendering tool is available, deliver the concept and label SVG/vector production as outstanding. |
| Wordmark or asset with exact copy | Establish the symbol/visual separately and typeset the wordmark/copy in a controllable editor when accuracy matters. Verify spelling, kerning, readability, and platform-size rendering. |
| Existing approved artwork with a requested change | Edit only the named element. Identify the image's role, restate what must remain unchanged, and inspect for unintended drift. |

Do not turn a simple pictogram request into a photographic scene. A social avatar is usually a logo/profile crop, while an app icon, favicon, and product/store thumbnail are different assets with different crop and output requirements.

## Prompt for the intended visual, not for a quality slogan

Keep the user brief as the source of truth. A useful generation prompt describes only the details that shape this image:

- **Purpose and medium:** brand campaign photograph, editorial portrait, cinematic still, catalog product photography, flat vector-like icon concept, etc.
- **Subject and action:** who or what is visible, pose, expression, product orientation, and essential attributes.
- **Environment:** location, background, materials, and relevant props. Do not add props or story details that the brief does not support.
- **Composition:** shot scale, viewpoint, focal point, aspect ratio, and negative space only when the placement needs copy or a logo. Give separate aspect ratios their own composition.
- **Light and color:** light source, direction, softness/contrast, time or atmosphere, color grade, and palette relationship to the brand.
- **Surface realism:** when photorealism is wanted, ask for believable skin, hair, fabric, glass, metal, paper, or product-material detail as relevant; avoid overly smooth skin, plastic texture, impossible reflections, and polished 3D rendering unless requested.
- **Constraints:** exact approved marks or product features to preserve, verbatim copy if necessary, and unwanted text, watermarks, duplicate objects, or unrelated logos.

For **cinematic realism**, decide whether the user means a photograph with cinematic composition or stylized film concept art. If the prompt makes that clear, proceed; otherwise ask. Specify a motivated light source, controlled depth of field, camera viewpoint, atmospheric depth, and restrained color grading only when these serve the requested mood. Do not stack vague phrases such as “8K, ultra, award-winning, hyper-detailed” in place of concrete visual direction.

For **professional photoshoots**, define the shoot category (brand campaign, editorial portrait, lifestyle, fashion, or product catalog), audience impression, subject direction, wardrobe/materials, setting, lighting, framing, and retouching level. Preserve natural texture when the brief calls for realism. Avoid changing a real person's identity or a product's actual shape/label when fidelity matters.

For **logos and icons**, define the audience and brand idea first, then use a simple distinctive silhouette, a small number of shapes, purposeful negative space, restrained colors, and generous padding. Ask for one isolated mark per output rather than a mockup collage. Check it on light and dark backgrounds and at the smallest real display size. Do not use generated brand names, slogans, or legal symbols unless provided and spell-checked. A generated concept does not establish trademark availability or originality clearance.

For a vector logo deliverable, make sure the SVG is actual vector source rather than a PNG embedded in an SVG wrapper. Use a `viewBox` that frames the mark with consistent padding and avoid dependencies on externally linked images or unlicensed fonts. If text must be portable, either outline it with a suitable vector editor or document the font dependency. Render the SVG to inspect both the source design and the exported PNGs; a syntactically valid SVG that has not been visually rendered is not verified artwork. Export platform-required PNG/JPEG sizes from the master vector and check each export's dimensions and alpha as appropriate.

For a campaign photograph, a concise production prompt can follow this shape:

```text
Create a photorealistic [campaign/editorial/product] photograph for [brand and audience].
Subject and action: [who/what, pose, expression, essential product details].
Setting: [real place or studio set, relevant materials].
Framing: [shot scale and viewpoint]; compose for [target ratio] with [copy-safe space only if needed].
Lighting: [motivated source, direction, softness/contrast].
Photographic finish: [depth of field, natural skin/fabric/material detail, restrained color grade].
Brand cues: [approved palette and specific visual rules].
Constraints: [exact text if required; elements to preserve or avoid; no unrelated marks or watermark].
```

For a logo concept, start from brand positioning and audience, then specify one centered symbol/wordmark treatment, silhouette, geometry, spacing, approved colors, intended backgrounds, and whether the output is only a visual concept or must become a vector deliverable. Do not add generic slogans or decorative detail to fill empty space.

OpenAI's [image-prompting guide](https://developers.openai.com/api/docs/guides/image-prompting) and Canva's [logo-design principles](https://www.canva.com/learn/logo-design-principles/) provide further prompt and design examples. Use examples as starting points, not as permission to add unrequested details.

## Tool and export limits

Inspect the current image tool schema before use. As checked in Codex on 2026-10-05, its built-in `image_gen` tool accepted the prompt, reference images, and a transparent-background choice, but did not expose explicit output-pixel, quality, or file-format parameters. A request that says “generate at 1200 × 1500, high quality” in the prompt alone does not prove the resulting file has those pixels or a selectable quality setting.

For exact platform dimensions:

1. Generate at an aspect ratio and composition suitable for the target, using as much clean resolution as the available tool actually supports.
2. Inspect the resulting image and its file metadata. If the dimensions do not match the destination, crop and resize with an available image editor using a placement-specific crop; do not stretch non-proportionally or crop away the focal subject.
3. Recheck the exported pixel dimensions, format, file-size limit, and crop. Use PNG or WebP when transparency is required; verify the file has an alpha channel. A visible checkerboard pattern is not transparency.
4. If an exact export cannot be created in the available environment, deliver the generated concept and clearly state the target size and remaining export step. Do not claim that it is upload-ready.

OpenAI's [API guide](https://developers.openai.com/api/docs/guides/image-generation) documents size, quality, format, and background options for supported API workflows. These controls are API parameters, not automatically available in a built-in host tool. Do not switch to API/CLI or request credentials just to get those parameters unless the user explicitly selects that workflow.

Generated images are stored according to the host tool's own save-path rules. For project assets, place the chosen final files in the project and report their actual saved paths; do not assume an inline preview is already a project file.

## Composition feasibility preflight

Before generating or arranging a candidate, make a placement-specific map of the actual canvas, interface-safe areas, image/focal area, text/logo/CTA boxes, alignment anchors, and intended full-bleed or surround treatment. Estimate space from measured content, not a generic empty-space intuition. Test the longest required copy in the exact typeface, weight, size, and line height; verify line breaks, minimum padding, and legibility at the expected display scale. Compare top, bottom, and side margins and the relative area of text bands, imagery, and marks. Do not introduce a black side gap, crop, stretch, or oversized panel by accident. If the required copy does not fit, recompose or revise the approved copy with the user before export.

For image sets, use the same alignment anchors and spacing logic where consistency is required, while allowing different image subjects to keep their natural focal position. After any change to the text, dimensions, crop, or element placement, inspect the exact new export rather than relying on the previous preview.

## Review gate

Review each candidate against the brief and placement. Ask these questions before calling it final:

1. **Brand fit:** Does the image communicate the requested positioning, audience, and tone? Are palette and image treatment consistent across the asset set?
2. **Content integrity:** Are the subject, product details, labels, words, and reference-image invariants correct? Are there invented marks, artifacts, extra objects, or watermarks?
3. **Realism, when requested:** Do anatomy, hands, gaze, hair/skin texture, object geometry, contact shadows, reflections, and perspective look plausible at normal viewing size? Do lighting and materials agree with the scene?
4. **Layout:** Does the image have the intended focal hierarchy? Are faces, marks, and copy within the verified safe area and readable in the platform crop or small-size preview?
5. **File readiness:** Do actual pixel dimensions, aspect ratio, format, transparency, and file size meet the current platform requirement?

If one check fails, make a focused correction and inspect again. Avoid broad prompt rewrites that may fix one issue while changing a correct part of the image. When presenting alternatives, explain the meaningful visual difference and identify which one best meets the brief; don't call a candidate final just because it looks polished.

For each asset, report a compact readiness state: `READY` only when the required visual checks and technical export checks pass; `NEEDS_CORRECTION` when a defect is visible; `UNVERIFIED` when a required property (such as exact dimensions or alpha transparency) could not be checked. A polished appearance does not compensate for an unmet mandatory requirement.

For text over branded images, WCAG 2.2 AA specifies 4.5:1 contrast for normal text and 3:1 for large text (with an exception for text that is part of a logo). Use the W3C [contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) for digital-content artwork where contrast is under the designer's control.
