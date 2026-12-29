EXPLORATION_QUERIES = {
    "overview_kpis": {
        "title": "Dataset Overview Metrics",
        "sql": """
            SELECT
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                ROUND(SUM(COALESCE(INJURIES_TOTAL, 0)), 0) AS total_injuries,
                ROUND(SUM(COALESCE(INJURIES_FATAL, 0)), 0) AS total_fatalities,
                COUNT(DISTINCT STREET_NAME) AS unique_streets,
                MIN(year) AS start_year,
                MAX(year) AS end_year
            FROM CrashTable;
        """,
    },
    "crashes_by_year": {
        "title": "Exploration: Crashes by Year",
        "sql": """
            SELECT
                year,
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                SUM(CASE WHEN COALESCE(INJURIES_TOTAL, 0) > 0 THEN 1 ELSE 0 END) AS injury_crashes
            FROM CrashTable
            WHERE year IS NOT NULL AND year <> 'None'
            GROUP BY year
            ORDER BY year ASC;
        """,
    },
    "top_causes_overall": {
        "title": "Exploration: Top 10 Primary Contributing Causes",
        "sql": """
            SELECT
                PRIM_CONTRIBUTORY_CAUSE,
                COUNT(CRASH_RECORD_ID) AS total_crashes
            FROM CrashTable
            WHERE PRIM_CONTRIBUTORY_CAUSE IS NOT NULL
            GROUP BY PRIM_CONTRIBUTORY_CAUSE
            ORDER BY total_crashes DESC
            LIMIT 10;
        """,
    },
}

ADVANCED_QUERIES = [
    {
        "id": "q01_weather_crash_type",
        "title": "1. Top 5 Most Dangerous Weather & Crash Type Combinations",
        "insight": (
            "Highlights which weather and collision combinations occur most frequently, "
            "helping traffic authorities target weather-specific signage and advisories."
        ),
        "sql": """
            SELECT
                WEATHER_CONDITION,
                FIRST_CRASH_TYPE,
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                ROUND(SUM(COALESCE(INJURIES_TOTAL, 0)), 0) AS total_injuries
            FROM CrashTable
            WHERE WEATHER_CONDITION IS NOT NULL
              AND FIRST_CRASH_TYPE IS NOT NULL
            GROUP BY WEATHER_CONDITION, FIRST_CRASH_TYPE
            ORDER BY total_crashes DESC
            LIMIT 5;
        """,
    },
    {
        "id": "q02_top_injury_streets",
        "title": "2. Top 10 Streets with the Highest Number of Injury Crashes",
        "insight": (
            "Pinpoints high-burden arterial corridors where targeted engineering upgrades "
            "and police enforcement can reduce injuries the most."
        ),
        "sql": """
            SELECT
                STREET_NAME,
                COUNT(CRASH_RECORD_ID) AS injury_crash_count,
                ROUND(SUM(COALESCE(INJURIES_TOTAL, 0)), 0) AS total_injuries
            FROM CrashTable
            WHERE STREET_NAME IS NOT NULL
              AND COALESCE(INJURIES_TOTAL, 0) > 0
            GROUP BY STREET_NAME
            ORDER BY injury_crash_count DESC
            LIMIT 10;
        """,
    },
    {
        "id": "q03_injury_pct_by_crash_type",
        "title": "3. Percentage of Crashes Resulting in Injuries by Crash Type",
        "insight": (
            "Distinguishes high-frequency minor collisions from lower-frequency crash types "
            "that carry disproportionately high injury risk for insurers and urban planners."
        ),
        "sql": """
            SELECT
                FIRST_CRASH_TYPE,
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                SUM(CASE WHEN COALESCE(INJURIES_TOTAL, 0) > 0 THEN 1 ELSE 0 END) AS injury_crashes,
                ROUND(
                    100.0 * SUM(CASE WHEN COALESCE(INJURIES_TOTAL, 0) > 0 THEN 1 ELSE 0 END)
                    / COUNT(CRASH_RECORD_ID),
                    2
                ) AS injury_percentage
            FROM CrashTable
            WHERE FIRST_CRASH_TYPE IS NOT NULL
            GROUP BY FIRST_CRASH_TYPE
            ORDER BY injury_percentage DESC;
        """,
    },
    {
        "id": "q04_peak_hour_per_month",
        "title": "4. Peak Crash Hour for Each Month",
        "insight": (
            "Reveals seasonal shifts in peak crash timing so emergency services can adjust "
            "shift staffing and ambulance staging month by month."
        ),
        "sql": """
            WITH monthly_hourly AS (
                SELECT
                    CRASH_MONTH,
                    CRASH_HOUR,
                    COUNT(CRASH_RECORD_ID) AS crash_count
                FROM CrashTable
                WHERE CRASH_MONTH IS NOT NULL
                  AND CRASH_HOUR IS NOT NULL
                GROUP BY CRASH_MONTH, CRASH_HOUR
            ),
            ranked_hours AS (
                SELECT
                    CRASH_MONTH,
                    CRASH_HOUR,
                    crash_count,
                    ROW_NUMBER() OVER (
                        PARTITION BY CRASH_MONTH
                        ORDER BY crash_count DESC
                    ) AS rn
                FROM monthly_hourly
            )
            SELECT
                CRASH_MONTH,
                CRASH_HOUR AS peak_crash_hour,
                crash_count
            FROM ranked_hours
            WHERE rn = 1
            ORDER BY CRASH_MONTH ASC;
        """,
    },
    {
        "id": "q05_night_primary_causes",
        "title": "5. Top 5 Primary Causes of Crashes During Night Time (CRASH_HOUR >= 18)",
        "insight": (
            "Identifies driver behaviors and hazards driving evening/night crashes, "
            "supporting targeted nighttime enforcement and lighting improvements."
        ),
        "sql": """
            SELECT
                PRIM_CONTRIBUTORY_CAUSE,
                COUNT(CRASH_RECORD_ID) AS night_crash_count
            FROM CrashTable
            WHERE CRASH_HOUR >= 18
              AND PRIM_CONTRIBUTORY_CAUSE IS NOT NULL
            GROUP BY PRIM_CONTRIBUTORY_CAUSE
            ORDER BY night_crash_count DESC
            LIMIT 5;
        """,
    },
    {
        "id": "q06_daylight_vs_darkness_injuries",
        "title": "6. Average Number of Injuries: Daylight vs. Darkness Conditions",
        "insight": (
            "Quantifies how visibility affects crash severity, helping justify street-lighting "
            "investments along unlit high-speed corridors."
        ),
        "sql": """
            SELECT
                LIGHTING_CONDITION,
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                ROUND(AVG(COALESCE(INJURIES_TOTAL, 0)), 4) AS avg_injuries_per_crash
            FROM CrashTable
            WHERE LIGHTING_CONDITION IS NOT NULL
              AND (
                  UPPER(LIGHTING_CONDITION) LIKE '%DAYLIGHT%'
                  OR UPPER(LIGHTING_CONDITION) LIKE '%DARKNESS%'
              )
            GROUP BY LIGHTING_CONDITION
            ORDER BY avg_injuries_per_crash DESC;
        """,
    },
    {
        "id": "q07_traffic_control_avg_injuries",
        "title": "7. Traffic Control Device Type with Highest Average Injuries per Crash",
        "insight": (
            "Evaluates injury severity across intersection control types to prioritize "
            "signal upgrades, roundabouts, or pedestrian crossings."
        ),
        "sql": """
            SELECT
                TRAFFIC_CONTROL_DEVICE,
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                ROUND(AVG(COALESCE(INJURIES_TOTAL, 0)), 4) AS avg_injuries_per_crash
            FROM CrashTable
            WHERE TRAFFIC_CONTROL_DEVICE IS NOT NULL
            GROUP BY TRAFFIC_CONTROL_DEVICE
            ORDER BY avg_injuries_per_crash DESC
            LIMIT 10;
        """,
    },
    {
        "id": "q08_top_exact_locations",
        "title": "8. Top 5 Locations (Latitude/Longitude) with Highest Crash Frequency",
        "insight": (
            "Surfaces exact high-frequency intersections or road points that warrant immediate "
            "on-site engineering audits."
        ),
        "sql": """
            SELECT
                LATITUDE,
                LONGITUDE,
                COUNT(CRASH_RECORD_ID) AS crash_count
            FROM CrashTable
            WHERE LATITUDE IS NOT NULL
              AND LONGITUDE IS NOT NULL
            GROUP BY LATITUDE, LONGITUDE
            ORDER BY crash_count DESC
            LIMIT 5;
        """,
    },
    {
        "id": "q09_top_injury_rate_streets",
        "title": "9. Top 5 Streets with Highest Injury Rate (> 100 Crashes)",
        "insight": (
            "Controls for low-volume noise to expose streets where crashes are most likely "
            "to produce injuries, guiding safety-first redesigns."
        ),
        "sql": """
            SELECT
                STREET_NAME,
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                SUM(CASE WHEN COALESCE(INJURIES_TOTAL, 0) > 0 THEN 1 ELSE 0 END) AS injury_crashes,
                ROUND(
                    100.0 * SUM(CASE WHEN COALESCE(INJURIES_TOTAL, 0) > 0 THEN 1 ELSE 0 END)
                    / COUNT(CRASH_RECORD_ID),
                    2
                ) AS injury_rate_pct
            FROM CrashTable
            WHERE STREET_NAME IS NOT NULL
            GROUP BY STREET_NAME
            HAVING COUNT(CRASH_RECORD_ID) > 100
            ORDER BY injury_rate_pct DESC
            LIMIT 5;
        """,
    },
    {
        "id": "q10_most_common_crash_type_per_year",
        "title": "10. Most Common Crash Type for Each Year",
        "insight": (
            "Tracks whether the dominant collision pattern is changing over time, "
            "informing long-term road policy and driver-education campaigns."
        ),
        "sql": """
            WITH yearly_types AS (
                SELECT
                    year,
                    FIRST_CRASH_TYPE,
                    COUNT(CRASH_RECORD_ID) AS crash_count
                FROM CrashTable
                WHERE year IS NOT NULL
                  AND year <> 'None'
                  AND FIRST_CRASH_TYPE IS NOT NULL
                GROUP BY year, FIRST_CRASH_TYPE
            ),
            ranked_types AS (
                SELECT
                    year,
                    FIRST_CRASH_TYPE,
                    crash_count,
                    RANK() OVER (
                        PARTITION BY year
                        ORDER BY crash_count DESC
                    ) AS rnk
                FROM yearly_types
            )
            SELECT
                year,
                FIRST_CRASH_TYPE AS most_common_crash_type,
                crash_count
            FROM ranked_types
            WHERE rnk = 1
            ORDER BY year ASC;
        """,
    },
    {
        "id": "q11_day_highest_avg_crashes_per_hour",
        "title": "11. Day of Week with Highest Average Crashes per Hour",
        "insight": (
            "Shows which days place the heaviest hourly demand on emergency responders "
            "and traffic-control centers (1=Sunday through 7=Saturday)."
        ),
        "sql": """
            WITH daily_hourly AS (
                SELECT
                    CRASH_DAY_OF_WEEK,
                    CRASH_HOUR,
                    COUNT(CRASH_RECORD_ID) AS hourly_crashes
                FROM CrashTable
                WHERE CRASH_DAY_OF_WEEK IS NOT NULL
                  AND CRASH_HOUR IS NOT NULL
                GROUP BY CRASH_DAY_OF_WEEK, CRASH_HOUR
            )
            SELECT
                CRASH_DAY_OF_WEEK,
                CASE CRASH_DAY_OF_WEEK
                    WHEN 1 THEN 'Sunday'
                    WHEN 2 THEN 'Monday'
                    WHEN 3 THEN 'Tuesday'
                    WHEN 4 THEN 'Wednesday'
                    WHEN 5 THEN 'Thursday'
                    WHEN 6 THEN 'Friday'
                    WHEN 7 THEN 'Saturday'
                END AS day_name,
                ROUND(AVG(hourly_crashes), 2) AS avg_crashes_per_hour
            FROM daily_hourly
            GROUP BY CRASH_DAY_OF_WEEK
            ORDER BY avg_crashes_per_hour DESC;
        """,
    },
    {
        "id": "q12_high_risk_time_slots",
        "title": "12. High-Risk Time Slots (Morning / Afternoon / Evening / Night)",
        "insight": (
            "Buckets crashes into operational shifts to identify which time window drives "
            "the highest injury volume for patrol and EMS scheduling."
        ),
        "sql": """
            WITH bucketed_crashes AS (
                SELECT
                    CASE
                        WHEN CRASH_HOUR BETWEEN 6 AND 11 THEN 'Morning (06:00-11:59)'
                        WHEN CRASH_HOUR BETWEEN 12 AND 16 THEN 'Afternoon (12:00-16:59)'
                        WHEN CRASH_HOUR BETWEEN 17 AND 20 THEN 'Evening (17:00-20:59)'
                        ELSE 'Night (21:00-05:59)'
                    END AS time_slot,
                    INJURIES_TOTAL
                FROM CrashTable
                WHERE CRASH_HOUR IS NOT NULL
            )
            SELECT
                time_slot,
                COUNT(*) AS total_crashes,
                SUM(CASE WHEN COALESCE(INJURIES_TOTAL, 0) > 0 THEN 1 ELSE 0 END) AS injury_crashes,
                ROUND(SUM(COALESCE(INJURIES_TOTAL, 0)), 0) AS total_injuries
            FROM bucketed_crashes
            GROUP BY time_slot
            ORDER BY injury_crashes DESC;
        """,
    },
    {
        "id": "q13_top3_causes_per_crash_type",
        "title": "13. Top 3 Contributing Causes for Each Crash Type",
        "insight": (
            "Links each collision type to its leading root causes so insurers and safety teams "
            "can design targeted prevention interventions."
        ),
        "sql": """
            WITH cause_counts AS (
                SELECT
                    FIRST_CRASH_TYPE,
                    PRIM_CONTRIBUTORY_CAUSE,
                    COUNT(CRASH_RECORD_ID) AS crash_count
                FROM CrashTable
                WHERE FIRST_CRASH_TYPE IS NOT NULL
                  AND PRIM_CONTRIBUTORY_CAUSE IS NOT NULL
                GROUP BY FIRST_CRASH_TYPE, PRIM_CONTRIBUTORY_CAUSE
            ),
            ranked_causes AS (
                SELECT
                    FIRST_CRASH_TYPE,
                    PRIM_CONTRIBUTORY_CAUSE,
                    crash_count,
                    ROW_NUMBER() OVER (
                        PARTITION BY FIRST_CRASH_TYPE
                        ORDER BY crash_count DESC
                    ) AS cause_rank
                FROM cause_counts
            )
            SELECT
                FIRST_CRASH_TYPE,
                cause_rank,
                PRIM_CONTRIBUTORY_CAUSE,
                crash_count
            FROM ranked_causes
            WHERE cause_rank <= 3
            ORDER BY FIRST_CRASH_TYPE ASC, cause_rank ASC;
        """,
    },
    {
        "id": "q14_yoy_crash_growth",
        "title": "14. Year-over-Year (YoY) Growth Rate of Crashes",
        "insight": (
            "Measures annual crash volume momentum using LAG() to evaluate whether city-wide "
            "safety initiatives are bending the curve."
        ),
        "sql": """
            WITH yearly_counts AS (
                SELECT
                    year,
                    COUNT(CRASH_RECORD_ID) AS total_crashes
                FROM CrashTable
                WHERE year IS NOT NULL AND year <> 'None'
                GROUP BY year
            ),
            with_lag AS (
                SELECT
                    year,
                    total_crashes,
                    LAG(total_crashes) OVER (ORDER BY year ASC) AS prev_year_crashes
                FROM yearly_counts
            )
            SELECT
                year,
                total_crashes,
                prev_year_crashes,
                CASE
                    WHEN prev_year_crashes IS NULL OR prev_year_crashes = 0 THEN NULL
                    ELSE ROUND(
                        100.0 * (total_crashes - prev_year_crashes) / prev_year_crashes,
                        2
                    )
                END AS yoy_growth_pct
            FROM with_lag
            ORDER BY year ASC;
        """,
    },
    {
        "id": "q15_hotspot_zones",
        "title": "15. Top 10 Crash Hotspot Zones (Lat/Lon Rounded to 2 Decimals)",
        "insight": (
            "Aggregates nearby crashes into geographic grid zones to pinpoint city-scale "
            "hotspots for infrastructure funding and patrol deployment."
        ),
        "sql": """
            SELECT
                ROUND(LATITUDE, 2) AS zone_lat,
                ROUND(LONGITUDE, 2) AS zone_lon,
                COUNT(CRASH_RECORD_ID) AS total_crashes,
                ROUND(SUM(COALESCE(INJURIES_TOTAL, 0)), 0) AS total_injuries
            FROM CrashTable
            WHERE LATITUDE IS NOT NULL
              AND LONGITUDE IS NOT NULL
            GROUP BY ROUND(LATITUDE, 2), ROUND(LONGITUDE, 2)
            ORDER BY total_crashes DESC
            LIMIT 10;
        """,
    },
]
