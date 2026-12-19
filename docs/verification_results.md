# Integration verification results

Actual local Dominick's data (1,921,794 rows). Verification is technical evidence, not a grade or human usability study. The original synthetic tests remain separately documented.

## Reproducibility
- Preprocessing notebook: passed in a fresh Jupyter kernel (30.37 s). Cleaned CSV SHA-256: c9dc7eac3ddba3954446964b0ec92738d74558f934c3095b1ce897547db317de.
- EDA notebook: passed in a fresh Jupyter kernel with eight chart exports (8.83 s).
- The shared CSV matches the independently reproduced Shifa pipeline; the dashboard uses the same schema.

## Final automated functional checks
| Test | Status | Evidence |
|---|---|---|
| Real full-data KPI totals | PASS | {'Estimated sales': '$87.69M', 'Estimated gross profit': '$15.97M', 'Gross margin': '18.22%', 'Units sold': '72.91M', 'Loss-making records': '0.99%'} |
| First app load | PASS | 3.07 seconds (local test, excludes browser rendering) |
| Real data page: Overview | PASS | 3 Plotly charts; 0.57s backend rerun |
| Real data page: Products | PASS | 3 Plotly charts; 0.45s backend rerun |
| Real data page: Weekly trends | PASS | 1 Plotly charts; 0.42s backend rerun |
| Real data page: Promotions | PASS | 2 Plotly charts; 0.34s backend rerun |
| Real data page: Stores | PASS | 3 Plotly charts; 0.44s backend rerun |
| Real data page: Data | PASS | 0 Plotly charts; 0.29s backend rerun |
| Combined week/category/promotion/store filters | PASS | 153 records; {'Estimated sales': '$10,145', 'Estimated gross profit': '$1,948', 'Gross margin': '19.20%', 'Units sold': '6,556', 'Loss-making records': '11.11%'} |
| Six pages under combined filters | PASS | all pages rendered correctly |
| Empty selection | PASS | friendly warning |
| Reset filters | PASS | all full-data KPI totals restored |
| Like-for-like category comparison | PASS | 297 common weeks; 1710566 rows |
| Weekly measure and rolling average | PASS | gross profit with 13-week control |
| Store reporting coverage control | PASS | maximum observed-week threshold |
| Product minimum-record threshold | PASS | friendly warning for narrow real selection |
| Missing local file | PASS | setup guidance shown |
| Missing required column | PASS | clear validation message |
| Regenerated CSV cache invalidation | PASS | temporary synthetic file, refreshed totals |

Exact underlying full-dataset checkpoints: sales $87,685,037.81666663; estimated gross profit $15,972,087.644460252; weighted gross margin 18.21529424193779%; units 72,913,842; 259 products; 93 stores.

## Final browser checks
Browser: Microsoft Edge (isolated headless, 1366x900).
| Page | Plotly charts | Outcome | Screenshot |
|---|---:|---|---|
| Overview | 3 | PASS | [View](../screenshots/01-overview.png) |
| Products | 3 | PASS | [View](../screenshots/02-products.png) |
| Weekly trends | 1 | PASS | [View](../screenshots/03-weekly-trends.png) |
| Promotions | 2 | PASS | [View](../screenshots/04-promotions.png) |
| Stores | 3 | PASS | [View](../screenshots/05-stores.png) |
| Data | 0 | PASS | [View](../screenshots/06-aggregated-data.png) |

- Weekly aggregate CSV download: PASS (693 rows compared against expected aggregates).
- Matched-week filter: PASS (1,710,566 retained records).
- No browser page errors; page width equals viewport width; checked visible KPI text.
- [Matched-week filter screenshot](../screenshots/07-matched-week-filter.png).
- Browser tests are not a human usability study.

## Human review not yet performed
The team must complete their own interpretation and usability feedback. Do not treat automated page rendering as proof of human satisfaction.

## Visual redesign re-verification (19 December 2026)

The original layout was refreshed using familiar enterprise BI principles: a restrained warm neutral palette, fixed visual hierarchy, consistent category colours, direct margin labels and a larger weekly trend chart. The design is original; general guidance: [Carbon Design System dashboard guidance](https://carbon-website-git-data-viz.carbon-design-system.vercel.app/data-visualization/dashboard).
- Re-ran all 19 real-data functional checks: PASS. Full-data KPI values, all six page chart counts, combined filters and 297 common weeks unchanged.
- Re-ran Edge browser verification: PASS on all six pages at 1366 x 900; 693 downloaded aggregate rows matched; matched-week filter retained 1,710,566 records. All seven aggregate screenshots were regenerated.
- No changes to source files, cleaning, metrics or analyses. This is automated technical verification, not newly collected human usability feedback.
## Retail in Motion (20 December 2026)

The presentation was redesigned with a landing page, muted retail video, credited retail photography, local typefaces, an About page, horizontal navigation and collapsible filter controls.

- All 20 real-data functional checks passed, including cross-section filter preservation.
- Edge browser verification passed for muted video playback, loaded typefaces, all six analytics views, About, a download of 693 aggregate records, the matched-week filter, and responsive 1366 px and 390 px views.
- Screenshots 00–11 were regenerated and visually reviewed. The existing dataset, preprocessing, KPI equations and analytical measures are unchanged.
- Raw and cleaned data remain local and excluded from Git. No human usability study was performed.
- Authorized campus photos were not supplied; the About page links to the official AIU website instead.
