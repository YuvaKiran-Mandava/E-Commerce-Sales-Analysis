# Wayfair E-Commerce Sales Review (2024–2025)

Analyzing 9,207 unique orders (2024–2025), Wayfair generated $1.88M in net merchandise revenue (+21.2% YoY) and expanded gross margin from 47.8% to 50.4%—while exposing an 11.7% Furniture return rate and +40.8% YoY growth in Storage.

## Repository Structure

```text
├── README.md                          # Project summary, methodology, findings & recommendations
├── analysis.py                        # Reproducible Python script (cleaning, analysis & charts)
├── chart1_monthly_revenue.png         # Monthly net merchandise revenue (2024 vs. 2025)
├── chart2_category_revenue.png        # Net revenue by category (2024 vs. 2025)
├── chart3_seasonal_mix.png            # Seasonal shift in category mix (% of monthly revenue)
└── chart4_returns_aov.png             # Return & cancel rates vs. order AOV by category
```

> **Note:** Raw CSV files (`customers.csv`, `orders.csv`, `order_items.csv`, `products.csv`) are expected in the repository root or working directory when running `analysis.py`.

---

## 1. Data Audit & Cleaning Decisions

Every table was checked for duplicates, nulls, inconsistent labels, negative amounts, and orphan foreign keys before analysis:

| File | Raw Shape | Issues Found | Cleaning Decision |
| :--- | :--- | :--- | :--- |
| **`orders.csv`** | 9,245 rows × 7 cols | **38 exact duplicate rows** (duplicate `order_id`). **7,834 nulls** in `discount_code`. | Dropped the 38 duplicate rows → **9,207 unique orders**. Kept `discount_code` nulls (represents orders without a promo code). Parsed `order_date` with `parse_dates=["order_date"]` and derived `month`. |
| **`order_items.csv`** | 15,608 rows × 5 cols | **199 missing `unit_price` values** (81 in 2024, 118 in 2025). | Verified across all 15,409 non-null rows that `unit_price == list_price` in 2024 (**1.00×**) and `unit_price == round(list_price * 1.05, 2)` in 2025 (**1.05×**). Imputed missing prices using this exact year-specific rule instead of dropping rows or using a flat average. |
| **`products.csv`** | 90 rows × 5 cols | **24 inconsistent category label variants** (mixed casing and leading/trailing spaces such as `decor`, ` Kitchen`, `BEDDING`, `Storage `). | Standardized with `.str.strip().str.title()` into **8 clean categories**. Verified `list_price > unit_cost` for all 90 SKUs. |
| **`customers.csv`** | 3,600 rows × 4 cols | None. | Retained all 3,600 records. Verified zero orphan `customer_id` or `product_id` keys across joins. |

---

## 2. Revenue Definition

* **Included Orders:** Only orders with `status == 'completed'` (**8,456 orders**: 3,867 in 2024 and 4,589 in 2025). **Canceled** (344 orders, 3.7%) and **returned** (407 orders, 4.4%) orders are excluded from revenue.
* **Net Merchandise Revenue Formula:**
  $$\text{Net Merchandise Revenue} = \sum (\text{quantity} \times \text{unit\_price} - \text{discount\_amount})$$
* **Excluded from Product Revenue:** `shipping_fee` ($6,067.35 in 2024; $7,068.15 in 2025) is tracked separately so product and category comparisons reflect true merchandise sales.
* **Two-Year Baseline:** **$1,881,974.28** total completed net merchandise revenue (**$850,786.45** in 2024; **$1,031,187.83** in 2025).

---

## 3. Monthly Revenue Trend & Seasonality (2024 vs. 2025)

Completed net revenue grew **+21.2% YoY** (+$180.4K), driven mainly by **order volume (+18.7%)** rather than **AOV (+2.1%, from $220.01 to $224.71)**. Gross margin expanded **+2.6 percentage points** (47.8% → 50.4%) following the 5% price increase in 2025.

* **Holiday Peak (Nov–Dec):** November is the strongest month in both years ($100.6K in 2024; $130.1K in 2025, **+29.3% YoY**), while December posted the softest YoY growth (+5.1%), pointing to earlier holiday demand.
* **Summer Peak (May–Aug):** Mid-year demand surged in 2025, led by June ($92.3K, +37.4%) and August ($91.5K, +46.1%).
* **Troughs:** January–February and September remain consistently soft.

![Wayfair Monthly Net Merchandise Revenue](Chart1_Monthly_Revenue.png)

---

## 4. Category Performance, Seasonal Mix & Return Rates

| Category | 2024 Rev | 2025 Rev | YoY Growth | Gross Margin | Return Rate | Cancel Rate | Order AOV |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Furniture** | $144,352 | $178,496 | +23.7% | 46.2% | **11.7%** | 3.1% | **$508.38** |
| **Kitchen** | $123,678 | $156,154 | +26.3% | 47.3% | 4.2% | 3.8% | $241.63 |
| **Decor** | $127,140 | $150,821 | +18.6% | 51.2% | 4.2% | 3.5% | $238.04 |
| **Bedding** | $123,828 | $143,197 | +15.6% | 51.2% | 5.1% | 3.3% | $290.44 |
| **Outdoor** | $117,207 | $130,544 | +11.4% | 50.0% | 4.4% | 3.7% | $336.11 |
| **Lighting** | $106,184 | $131,664 | +24.0% | 47.5% | **4.0%** | **2.9%** | $345.14 |
| **Storage** | $58,000 | $81,685 | **+40.8%** | **55.6%** | 4.2% | 3.4% | $234.21 |
| **Bath** | $50,397 | $58,627 | +16.3% | 46.8% | 4.4% | **4.6%** | $212.46 |

* **Top-selling products by revenue:** Cotton Patio Chair ($67.0K), Classic Dining Chair Pair ($52.0K), Coastal Picture Frame Set ($44.2K), Ceramic Quilt ($41.4K), and Bamboo Nightstand ($41.4K).
* **Seasonal Mix:** **Outdoor** surges from **2.2%** of revenue in January to **29.7% in June**; **Decor** climbs from **9.6%** in July to **24.0% in December**.

![Category Revenue](Chart2_Category_Revenue.png)
![Seasonal Mix](Chart3_Seasonal_Mix.png)
![Return & Cancel Rates vs AOV](Chart4_Returns_Aov.png)

---

## 5. Executive Summary for Next Year's Plan

### Three Key Findings
1. **Strong, margin-accretive growth:** Net revenue grew **+21.2% YoY** ($850.8K → $1,031.2K) as completed orders climbed **+18.7%** and gross margin expanded **+2.6 points** (47.8% → 50.4%) after the 2025 5% price increase.
2. **Furniture is both the biggest revenue engine and the biggest leak:** It drives **17.2% of revenue** ($322.8K) with a **$508 AOV**, but carries an **11.7% return rate** (nearly 3× the 4.0%–5.1% range of other categories) and the lowest gross margin (**46.2%**).
3. **Storage is the breakout star, and seasonality creates two distinct peaks:** **Storage** grew **+40.8% YoY** at the highest gross margin (**55.6%**) and a low **7.5%** combined loss rate. **Outdoor** drives summer (nearly **30% of June revenue**) while **Decor** drives Q4 (**22%–24% of Nov–Dec revenue**), leaving Jan–Feb and Sep soft.

### Two Recommendations
1. **Attack Furniture returns before chasing more Furniture volume:** Audit return reasons (shipping damage, sizing mismatch, finish expectations), upgrade dimensions/room-scale imagery, and incentivize exchanges or store credit. Lowering Furniture's return rate from **11.7% toward 7%–8%** would recover ~35–45 completed orders per year at a $508 AOV.
2. **Reallocate growth budget toward high-margin Storage/Lighting and smooth off-peak months:** Expand SKU assortment and cross-sell bundles in **Storage** (+40.8% YoY, 55.6% margin) and **Lighting** (lowest loss rate at 6.9%, $345 AOV). Use **Storage/Bedding refreshes** in Jan–Feb, lock in **Outdoor** inventory by March ahead of the Apr–Aug surge, and capture holiday demand earlier in Oct–Nov.

---

## How to Reproduce

```bash
pip install pandas numpy matplotlib
python analysis.py
```
