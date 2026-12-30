# Working canvases

These are design starting points in pixels, never upload requirements. Check the live placement per [platform evidence](../platform-specs.md) and record changes before export. Recompose for every crop.

| Destination | Draft canvas | Preview |
| --- | --- | --- |
| Instagram | portrait feed 1080x1350, square 1080x1080, Story/Reel 1080x1920 | grid crop and caption overlays |
| Facebook | feed 1080x1350, link 1200x630, Story 1080x1920 | mobile and desktop cards |
| Pinterest | Pin 1000x1500, vertical motion 1080x1920 | title at tile size |
| YouTube | thumbnail 3840x2160, banner 2560x1440, Shorts 1080x1920 | duration badge, TV and phone crops |
| TikTok, Snapchat | vertical 1080x1920 | action rail and subtitles |
| LinkedIn | square 1200x1200, Page link 1200x627 | mobile truncation |
| X | landscape 1600x900, header 1500x500 | avatar overlap and timeline |
| Threads, Bluesky, Reddit | square 1080x1080, landscape 1600x900 | gallery and community previews |
| Profile images | 1024x1024 master | round and square masks |

For web, test CSS widths 320, 390, 768, 1024, 1440 and 1920 plus intermediate widths and landscape. Choose breakpoints where content fails. Check zoom, focus, touch targets, overflow, contrast and dark mode. Export raster assets at rendered width times device density (e.g. 360 CSS px at 2x needs 720 px). Use responsive sources and separate art direction for narrow heroes. Proof full-screen slides at 1920x1080 or the supplied venue ratio.

Use config/platform-registry.json to record each new placement separately. Split organic, paid, profile, gallery and storefront placements. Recheck official sources on every production run. If unavailable record the limitation, keep sizes provisional and require preview before upload claims. Never stretch assets.
