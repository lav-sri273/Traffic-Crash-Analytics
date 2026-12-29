# Project Report: Traffic Crash Analytics & Safety Intelligence Platform

## 1. Dataset Summary
- **Source:** Chicago Data Portal — Traffic Crashes (`CrashTable` in SQLite)
- **Total Records Loaded:** `[Insert from load_data.py output]`
- **Date Range:** `[Start Year]` to `[End Year]`

## 2. Key Analytical Findings
- **Weather & Crash Type (Q1):** Most frequent combination was `[Weather + Crash Type]` with `[Count]` crashes.
- **High-Risk Streets (Q2 & Q9):** `[Street Name]` recorded the most injury crashes (`[Count]`), while `[Street Name]` had the highest injury rate (`[%]`) among streets with >100 crashes.
- **Time-Based Risk (Q4, Q5, Q11, Q12):** Peak injury crashes occurred during the `[Time Slot]` bucket; nighttime crashes (`>= 18:00`) were led by `[Primary Cause]`.
- **Lighting & Severity (Q6):** Average injuries per crash were `[Daylight Avg]` in daylight vs. `[Darkness Avg]` in darkness conditions.
- **Year-over-Year Trend (Q14):** Most recent YoY crash volume change was `[%]`.
- **Hotspot Zones (Q15):** Highest-density 0.01° grid zone centered at `([Lat], [Lon])` with `[Count]` crashes.

## 3. Recommendations for Stakeholders
- **Traffic Authorities:** Prioritize signal/lighting upgrades on the top 10 injury streets and hotspot zones.
- **Emergency Services:** Align ambulance staging with the peak monthly hour and highest-volume day-of-week shift.
- **Urban Planning & Policy:** Focus enforcement and engineering countermeasures on the top nighttime and crash-type-specific contributing causes.
