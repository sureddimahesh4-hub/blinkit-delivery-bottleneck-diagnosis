from generate_data import build_dataset
data = build_dataset()


# Task 1: Day parts
def day_part(hour):
    if hour <= 10:
        return "Morning"
    elif hour <= 15:
        return "Afternoon"
    elif hour <= 20:
        return "Evening"
    else:
        return "Late night"


print("=== TASK 1: DAY PARTS ===")
test_hours = [6, 10, 11, 15, 16, 20, 21, 23]
for h in test_hours:
    print(f"Hour {h}: {day_part(h)}")

mismatch_day_part = 0
for order in data["orders"]:
    if order["day_part"] != day_part(order["order_hour"]):
        mismatch_day_part += 1
print(f"Stored day_part mismatch count: {mismatch_day_part}\n")


# Task 2: Look-ups and the store with no orders
print("=== TASK 2: LOOK-UPS AND ZERO-ORDER STORE ===")
cluster_lookup = {c["cluster_id"]: (c["cluster_name"], c["city"]) for c in data["clusters"]}

store_lookup = {}
for s in data["dark_stores"]:
    c_name, city = cluster_lookup[s["cluster_id"]]
    store_lookup[s["store_id"]] = (s["store_name"], c_name, city)

category_lookup = {c["category_id"]: c["category_name"] for c in data["categories"]}

active_store_ids = set()
for order in data["orders"]:
    active_store_ids.add(order["store_id"])

for s in data["dark_stores"]:
    if s["store_id"] not in active_store_ids:
        print(f"Store with no orders: ID={s['store_id']}, Name={s['store_name']}")

print(f"Total orders loaded: {len(data['orders'])}\n")


# Task 3: Reusable statistics function
def segment_stats(rows):
    n = len(rows)
    if n == 0:
        return (0, 0.0, 0.0, 0.0, 0)

    compliant_count = 0
    total_delivery = 0
    freq = {}

    for r in rows:
        dm = r["delivery_minutes"]
        if dm <= 10:
            compliant_count += 1
        total_delivery += dm
        freq[dm] = freq.get(dm, 0) + 1

    mean_raw = total_delivery / n
    sq_diff_sum = 0.0
    for r in rows:
        diff = r["delivery_minutes"] - mean_raw
        sq_diff_sum += diff * diff
    std_raw = (sq_diff_sum / n) ** 0.5

    max_freq = max(freq.values())
    mode_val = min(k for k, v in freq.items() if v == max_freq)

    compliance_pct = round(100.0 * compliant_count / n, 1)
    mean_delivery = round(mean_raw, 2)
    std_dev = round(std_raw, 2)

    return (n, compliance_pct, mean_delivery, std_dev, mode_val)


print("=== TASK 3: OVERALL STATISTICS ===")
all_stats = segment_stats(data["orders"])
print(f"All orders stats (n, compliance_pct, mean_delivery, std_dev, mode): {all_stats}")

flag_disagreements = 0
for order in data["orders"]:
    computed_flag = 1 if order["delivery_minutes"] <= 10 else 0
    if computed_flag != order["within_10_min"]:
        flag_disagreements += 1
print(f"Compliant flag disagreement count: {flag_disagreements}\n")


# Task 4: Segment tables
def print_segment_table(title, grouped_dict, sort_keys=None):
    print(f"--- {title} ---")
    header = "{:<30} {:>8} {:>12} {:>14} {:>10} {:>8}".format(
        "Segment", "Orders", "Compliance%", "MeanDelivery", "StdDev", "Mode"
    )
    print(header)
    print("-" * len(header))
    keys = sort_keys if sort_keys is not None else sorted(grouped_dict.keys())
    for k in keys:
        n, comp, mean_d, std_d, mode_v = segment_stats(grouped_dict[k])
        print("{:<30} {:>8} {:>11.1f}% {:>14.2f} {:>10.2f} {:>8}".format(
            str(k), n, comp, mean_d, std_d, mode_v
        ))
    print()


print("=== TASK 4: SEGMENT TABLES ===")
by_hour = {}
by_cluster = {}
by_category = {}
by_day_part = {}

for order in data["orders"]:
    h = order["order_hour"]
    _, c_name, _ = store_lookup[order["store_id"]]
    cat_name = category_lookup[order["category_id"]]
    dp = order["day_part"]

    by_hour.setdefault(h, []).append(order)
    by_cluster.setdefault(c_name, []).append(order)
    by_category.setdefault(cat_name, []).append(order)
    by_day_part.setdefault(dp, []).append(order)

print_segment_table("By Order Hour", by_hour, sorted(by_hour.keys()))
print_segment_table("By Cluster Name", by_cluster, sorted(by_cluster.keys()))
print_segment_table("By Category Name", by_category, sorted(by_category.keys()))
print_segment_table("By Day Part", by_day_part, ["Morning", "Afternoon", "Evening", "Late night"])

qualifying_hours = []
for h, rows in by_hour.items():
    if len(rows) >= 100:
        n, comp, _, _, _ = segment_stats(rows)
        qualifying_hours.append((comp, h, n))

lowest_hour = min(qualifying_hours)
highest_hour = max(qualifying_hours)
print(f"Among hours with >= 100 orders -> Lowest compliance: Hour {lowest_hour[1]} ({lowest_hour[0]}%, n={lowest_hour[2]})")
print(f"Among hours with >= 100 orders -> Highest compliance: Hour {highest_hour[1]} ({highest_hour[0]}%, n={highest_hour[2]})\n")


# Task 5: Cells and the three bottleneck patterns
print("=== TASK 5: ALL 32 CELLS & TOP 3 BOTTLENECK PATTERNS ===")
day_parts_order = ["Morning", "Afternoon", "Evening", "Late night"]
all_cluster_names = [c["cluster_name"] for c in data["clusters"]]

cells = {(c_name, dp): [] for c_name in all_cluster_names for dp in day_parts_order}
for order in data["orders"]:
    _, c_name, _ = store_lookup[order["store_id"]]
    cells[(c_name, order["day_part"])].append(order)

header_cells = "{:<30} {:<12} {:>8} {:>12} {:>12} {:>8} {:>8}".format(
    "Cluster", "DayPart", "Orders", "Compliance%", "MeanDeliv", "StdDev", "Mode"
)
print(header_cells)
print("-" * len(header_cells))

qualifying_cells = []
non_qualifying_cells = []

for c_name in all_cluster_names:
    for dp in day_parts_order:
        rows = cells[(c_name, dp)]
        n, comp, mean_d, std_d, mode_v = segment_stats(rows)
        print("{:<30} {:<12} {:>8} {:>11.1f}% {:>12.2f} {:>12.2f} {:>8}".format(
            c_name, dp, n, comp, mean_d, std_d, mode_v
        ))
        if n >= 100:
            qualifying_cells.append(((c_name, dp), comp, n))
        else:
            non_qualifying_cells.append(((c_name, dp), comp, n))

print(f"\nTotal qualifying cells (>= 100 orders): {len(qualifying_cells)} out of {len(cells)}")

remaining = list(qualifying_cells)
bottlenecks = []
for rank in range(1, 4):
    best_idx = 0
    for i in range(1, len(remaining)):
        if remaining[i][1] < remaining[best_idx][1]:
            best_idx = i
    bottlenecks.append(remaining.pop(best_idx))

print("\nTop 3 Bottleneck Patterns (Rank Order):")
for idx, (cell_key, comp, n) in enumerate(bottlenecks, start=1):
    late_count = 0
    for r in cells[cell_key]:
        if r["delivery_minutes"] > 10:
            late_count += 1
    print(f"Rank {idx}: {cell_key[0]} | {cell_key[1]} -> Orders={n}, Compliance={comp}%, Late Orders={late_count}")

lowest_non_qual = non_qualifying_cells[0]
for item in non_qualifying_cells[1:]:
    if item[1] < lowest_non_qual[1]:
        lowest_non_qual = item
print(f"Lowest compliance non-qualifying cell (< 100 orders): {lowest_non_qual[0][0]} | {lowest_non_qual[0][1]} -> Compliance={lowest_non_qual[1]}%, Orders={lowest_non_qual[2]}\n")


# Task 7: Stage and Category Diagnosis for Bottlenecks
print("=== TASK 7: STAGE & CATEGORY DIAGNOSIS ===")
all_orders = data["orders"]
overall_pick_mean = sum(o["pick_minutes"] for o in all_orders) / len(all_orders)
overall_ride_mean = sum(o["ride_minutes"] for o in all_orders) / len(all_orders)
print(f"Network-wide mean pick_minutes: {overall_pick_mean:.2f}, mean ride_minutes: {overall_ride_mean:.2f}\n")

for idx, (cell_key, cell_comp, cell_n) in enumerate(bottlenecks, start=1):
    c_rows = cells[cell_key]
    cell_pick = sum(r["pick_minutes"] for r in c_rows) / cell_n
    cell_ride = sum(r["ride_minutes"] for r in c_rows) / cell_n
    pick_excess = cell_pick - overall_pick_mean
    ride_excess = cell_ride - overall_ride_mean

    if pick_excess >= 0.5 and pick_excess > ride_excess:
        stage = "picking"
    elif ride_excess >= 0.5 and ride_excess > pick_excess:
        stage = "riding"
    else:
        stage = "neither"

    print(f"Rank {idx}: {cell_key[0]} | {cell_key[1]} (Cell Compliance: {cell_comp}%)")
    print(f"  Mean Pick: {cell_pick:.2f}m (excess: {pick_excess:+.2f}m) | Mean Ride: {cell_ride:.2f}m (excess: {ride_excess:+.2f}m) -> Slow Stage: {stage}")

    cat_groups = {}
    for r in c_rows:
        cat_groups.setdefault(category_lookup[r["category_id"]], []).append(r)

    category_driven = False
    driven_cats = []
    for cat_name in sorted(cat_groups.keys()):
        cat_rows = cat_groups[cat_name]
        if len(cat_rows) >= 20:
            _, cat_comp, _, _, _ = segment_stats(cat_rows)
            gap = round(cell_comp - cat_comp, 1)
            print(f"    Category '{cat_name}': orders={len(cat_rows)}, compliance={cat_comp}%, gap={gap} pp")
            if gap >= 20.0:
                category_driven = True
                driven_cats.append(cat_name)

    print(f"  category-driven: {'yes' if category_driven else 'no'}")
    if category_driven:
        for d_cat in driven_cats:
            d_rows = [r for r in c_rows if category_lookup[r["category_id"]] == d_cat]
            other_rows = [r for r in c_rows if category_lookup[r["category_id"]] != d_cat]
            d_pick = sum(r["pick_minutes"] for r in d_rows) / len(d_rows)
            o_pick = sum(r["pick_minutes"] for r in other_rows) / len(other_rows)
            print(f"    -> '{d_cat}' mean pick_minutes: {d_pick:.2f}m vs other categories in cell: {o_pick:.2f}m")
    print()


# Task 8: Weekly decline by city (all orders vs outside top 3 bottlenecks)
print("=== TASK 8: CITY DECLINE (WEEKS 1-2 VS WEEKS 7-8) ===")
bottleneck_set = {b[0] for b in bottlenecks}

for city in ["Mumbai", "Bengaluru"]:
    w12_all = []
    w78_all = []
    w12_outside = []
    w78_outside = []

    for o in all_orders:
        _, c_name, o_city = store_lookup[o["store_id"]]
        if o_city != city:
            continue
        is_bn = (c_name, o["day_part"]) in bottleneck_set
        if o["order_week"] in (1, 2):
            w12_all.append(o)
            if not is_bn:
                w12_outside.append(o)
        elif o["order_week"] in (7, 8):
            w78_all.append(o)
            if not is_bn:
                w78_outside.append(o)

    n12_a, comp12_a, _, _, _ = segment_stats(w12_all)
    n78_a, comp78_a, _, _, _ = segment_stats(w78_all)
    fall_all = round(comp12_a - comp78_a, 1)

    n12_o, comp12_o, _, _, _ = segment_stats(w12_outside)
    n78_o, comp78_o, _, _, _ = segment_stats(w78_outside)
    fall_out = round(comp12_o - comp78_o, 1)

    print(f"City: {city}")
    print(f"  All orders:            Weeks 1-2 (n={n12_a}, comp={comp12_a}%) -> Weeks 7-8 (n={n78_a}, comp={comp78_a}%) | Fall = {fall_all} pp")
    print(f"  Outside 3 bottlenecks: Weeks 1-2 (n={n12_o}, comp={comp12_o}%) -> Weeks 7-8 (n={n78_o}, comp={comp78_o}%) | Fall = {fall_out} pp\n")

# Helper for Part D3 baseline B (all orders outside the 3 bottleneck patterns)
outside_all_weeks = [o for o in all_orders if (store_lookup[o["store_id"]][1], o["day_part"]) not in bottleneck_set]
n_out, comp_out, _, _, _ = segment_stats(outside_all_weeks)
print("=== PART D3 HELPER: BASELINE B (OUTSIDE 3 BOTTLENECKS) ===")
print(f"Orders outside 3 bottlenecks: n={n_out}, Compliance B={comp_out}%")
