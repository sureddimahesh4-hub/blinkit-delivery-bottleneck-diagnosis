# Blinkit Quick-Commerce Delivery Bottleneck Diagnosis

## Project Overview
This project diagnoses 10-minute delivery SLA bottlenecks across **17 dark stores** and **8 delivery clusters** in Mumbai and Bengaluru (`4,947` orders, `₹1,826,582` total order value). Using SQL relational analysis and Python segmentation, it isolates stage-level delays (in-store picking vs. last-mile riding) and quantifies targeted operational improvements.

---

## Key Diagnostic Findings
* **Overall Network Performance:** `76.7%` 10-minute SLA compliance (`9.26` min average delivery time; `1,155` late orders). Excluding the top 3 bottleneck hotspots, network baseline compliance is **`84.0%`**.
* **Concentrated Hotspots:** Just **3 of 32 cluster-by-day-part segments** account for `13.3%` of order volume (`659` orders) yet generate **`40.5%` of all late deliveries** (`468` late orders).
* **Isolated Stage Failures:** Each hotspot is driven by a single operational bottleneck rather than simultaneous picking and riding delays:

## Visual Insights

### 1. Pick vs. Ride Bottleneck Breakdown by Dark Store
![Store Bottleneck Breakdown](1_store_bottleneck_breakdown.png)

### 2. Hourly Order Surge vs. SLA Breach Trend
![Hourly SLA Breach Trend](2_hourly_sla_breach_trend.png)

### 3. SLA Breach Rate by Day Part
![Day Part SLA Breaches](3_daypart_sla_breaches.png)
| Rank | Cluster — Day Part | City | Orders | Compliance | Late Orders | Slow Stage | Root Cause |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- | :--- |
| **1** | **Andheri-Bandra West — Evening** | Mumbai | 294 | `9.2%` | 267 (`23.1%`) | **Picking** (`+3.73m` excess) | Store-wide evening picking congestion (`7.59m` vs `3.86m` avg) |
| **2** | **Whitefield-Marathahalli — Morning** | Bengaluru | 151 | `23.8%` | 115 (`10.0%`) | **Riding** (`+2.92m` excess) | Morning IT-corridor traffic congestion (`8.32m` vs `5.40m` avg) |
| **3** | **Koramangala-HSR — Afternoon** | Bengaluru | 214 | `59.8%` | 86 (`7.4%`) | **Picking** (`+0.97m` excess) | **Category-driven:** `Fresh Produce` takes `7.52m` to pick (`8.5%` compliance) |

* **Broader Trend:** Even outside the top 3 hotspots, compliance declined between Weeks 1–2 and Weeks 7–8 in both Mumbai (`-10.2` pp) and Bengaluru (`-11.1` pp), indicating gradual baseline picking strain across the network.

---

## Prioritised Action Plan (Target: `84.0%` Baseline)

| Priority | Target Segment | Concrete Action | Expected Impact | Effort |
| :--- | :--- | :--- | :--- | :---: |
| **1** | **Andheri-Bandra West — Evening** | Add 2 dedicated evening pickers (`16:00`–`21:00`) at `Andheri West DS-1` & `Bandra West DS-2` and pre-stage top evening SKUs before `16:00`. | **~220 late orders recovered** | Medium |
| **2** | **Whitefield-Marathahalli — Morning** | Pre-position morning riders (`08:00`–`11:00`) at `Whitefield DS-11` & `Marathahalli DS-12` and tighten micro-zone delivery radii. | **~91 late orders recovered** | High |
| **3** | **Koramangala-HSR — Afternoon** | Pre-pack high-demand `Fresh Produce` before `11:00` and assign a dedicated afternoon produce picker (`11:00`–`16:00`) at `Koramangala DS-9` & `HSR Layout DS-10`. | **~52 late orders recovered** | Low |

---

## Repository Structure & Workflow
* **`generate_data.py`**: Generates synthetic quick-commerce order and store datasets.
* **`schema.sql` & `load_data.sql`**: Creates the `blinkit_ops` relational schema (`clusters`, `dark_stores`, `categories`, `orders`) and populates records.
* **`queries.sql`**: Runs data integrity checks (confirming `0` orphan orders, `Thane East Pilot DS-17` as a zero-order pilot store, and transaction rollback safety) alongside SQL aggregation and index selectivity diagnostics.
* **`analysis.py`**: Executes segment compliance breakdowns, stage-excess diagnostics, and baseline calculations.
*
