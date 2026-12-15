# Final Project notes for Varshith Onteddu

These notes list what worked, what cost points, and tips. Video scored 19.85/20 from peer summary (or staff-only).

Graded commit: `final` at `989c617` (2026-12-05 20:33:43 -0500).
Target: B

## Score

| Area | Points | Out of | How the points were assigned |
|---|---|---|---|
| Artifact completeness | 29 | 30 | Static review vs Target B checklist |
| Video | 19.52 | 20 | Adjusted mean /50 × 20 (staff-only → 20) |
| Architecture document | 9 | 10 | `final/architecture.md` |
| README quality | 10 | 10 | `final/README.md` |
| Code quality | 14 | 15 | Structure, secrets check (static) |
| Integration with semester work | 14 | 15 | P1 / P2 / P3 in artifact |
| Subtotal (excl. video) | 76 | 80 |  |
| Total | 95.52 | 100 | Subtotal + video |

## What worked well
- Four sidebar views with filters; Activity Trends uses cumulative `SUM() OVER`.
- `docker compose up --build` initializes schema, sample, P3 indexes, and Streamlit.
- Spinners on each view; Discussion Explorer parameterized parent lookup.

## What cost points
### Artifact completeness (-1)
- Loading spinners exist but sample queries are fast; P3 speedup not surfaced in the UI (only in architecture text).
### Architecture document (-1)
- Solid diagram and P3 section; could go deeper on app/query layering.
### Code quality (-1)
- SQL centralized in `queries.py` but app.py is long with inline rendering logic.
### Integration with semester work (-1)
- P3 indexes applied and documented with bench numbers; artifact does not demonstrate live tuning effect on sample.

## Tips that did not cost points
- Committed relationally consistent sample is a strong reproducibility choice.
