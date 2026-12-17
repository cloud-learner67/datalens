# DataLens engineering journal

## 17 December 2026 · V1.3 · The Global Currency Race

The third story uses the ECB archive and a local Natural Earth map. The first live inspection found the trailing empty column and N/A gaps. The final retrieval at 03:26:55 UTC yielded 7,159 publication dates from 4 January 1999 to 16 December 2026. Of 41 source series, 29 had a latest quote. EUR brings the selectable set to 30. The standalone file was 1,677,583 bytes.

Keeping daily quotes once in the page allows any pair and any historical date without a matrix of precomputed conversions. Monthly frames depend on the selected currencies. For example, ISK has 2,341 missing observations after its first quote. The rankings disclose internal gaps and the charts report skipped months. An unavailable reference at the baseline requires a different reference or period.

The workflow retains the existing filename, triggers, Pages permissions, concurrency, Python version and Singapore dataset pacing. A five-minute ECB step follows HDB. The overall timeout increased from 20 to 26 minutes to accommodate sequential retrieval and deployment. All three outputs must pass local checks before artifact upload.

### Verification

- Live ECB requests returned HTTP 200. No simulated values were used in the story.
- All 17 unittest cases passed. Four currency tests use synthetic ZIPs to exercise schema, missing values, invalid data and preservation of prior output.
- Headless Edge loaded a staged copy of the public files with 1200 px and 375 px wrapper frames. The inner story widths were 1120 px and 328 px. Verified conversion direction, reciprocity, weekend fallback, map assignments, monthly cutoffs, controls, shared indices, hover details, history exclusions and ISK gaps. The homepage profile link, COE plot and HDB controls rendered.
- Parsed workflow YAML and executed its verification and assembly commands locally with Git Bash. Live Singapore refreshes and a hosted Actions deployment remain unverified.
- Deferred the optional multi-period table and heatmap.
