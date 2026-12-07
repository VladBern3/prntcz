# ADR 0002 — Designer canvas: Konva (used directly)

- Status: accepted
- Date: 2026-12-06

## Context

The plan asked to choose between Konva.js and Fabric.js. The designer needs: draggable,
resizable, rotatable raster logos inside print areas; a coloured garment silhouette; no
free-form drawing or text editing (yet).

## Decision

**Konva 10, used imperatively** inside one Vue component (`frontend/src/designer/DesignerCanvas.vue`),
without the `vue-konva` wrapper.

- Konva's Transformer covers move/scale/rotate with aspect-ratio lock out of the box.
- Scene-graph model fits "render state → emit geometry"; the canvas holds no business state.
- Imperative use avoids coupling to wrapper-library release cycles; one component is small.
- Fabric's strengths (rich text editing, free drawing, SVG import) are not needed — and SVG
  uploads are deliberately rejected for security.

No separate throwaway prototype was built; the decision is based on the requirements above and
validated by the working designer (browser check: upload, save, out-of-area detection).

## Consequences

- Geometry is pure TypeScript (`designer/geometry.ts`) mirrored from the backend
  (`app/services/designs.py::placement_fits`); the backend stays authoritative.
- The canvas itself is not covered by jsdom unit tests (no canvas in jsdom); geometry is.
  Playwright e2e for the designer is a follow-up.

## Update 2026-12-07 — product photos as mockups

- Source photos live in `shirtsImages/<color>-<side>.png` (transparent, square).
  `scripts/build_mockups.py` converts them to 920 px WebP in `frontend/public/mockups/` and writes
  per-photo calibration (collar top, torso center, px per mm assuming a 520 mm chest) to
  `frontend/src/designer/mockups.generated.json`. Re-run it after replacing photos.
- Print areas are placed on the photo in real millimetres (`designer/mockups.ts`), so their size
  relative to the shirt is physically plausible. `left_chest` is on the viewer's right.
- Colors without a photo (navy, red) use the white photo tinted with multiply blending.
- Products without photos fall back to the drawn silhouette.
