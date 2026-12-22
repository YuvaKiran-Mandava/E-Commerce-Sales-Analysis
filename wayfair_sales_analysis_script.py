import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


def load_and_audit():
    customers = pd.read_csv("customers.csv", parse_dates=["signup_date"])
    orders = pd.read_csv("orders.csv", parse_dates=["order_date"])
    order_items = pd.read_csv("order_items.csv")
    products = pd.read_csv("products.csv")

    orders["month"] = orders["order_date"].dt.to_period("M")

    print("=== DATA AUDIT ===")
    for name, df in [
        ("customers", customers),
        ("orders", orders),
        ("order_items", order_items),
        ("products", products),
    ]:
        print(f"{name}: {df.shape[0]} rows, {df.duplicated().sum()} duplicate rows")

    return customers, orders, order_items, products


def clean_data(orders, order_items, products):
    # 1. Remove exact duplicate orders (9,245 -> 9,207)
    orders = orders.drop_duplicates().copy()

    # 2. Standardize product categories (24 variants -> 8 clean labels)
    products = products.copy()
    products["category"] = products["category"].str.strip().str.title()

    # 3. Join tables and impute missing unit_price using year-specific rule:
    #    2024: unit_price == list_price (1.00x)
    #    2025: unit_price == round(list_price * 1.05, 2) (1.05x)
    oi = order_items.merge(
        orders[["order_id", "order_date", "status"]], on="order_id", how="left"
    ).merge(
        products[["product_id", "product_name", "category", "list_price", "unit_cost"]],
        on="product_id",
        how="left",
    )
    oi["year"] = oi["order_date"].dt.year
    oi["month_num"] = oi["order_date"].dt.month

    m_null = oi["unit_price"].isnull()
    oi.loc[m_null & (oi["year"] == 2024), "unit_price"] = oi.loc[
        m_null & (oi["year"] == 2024), "list_price"
    ]
    oi.loc[m_null & (oi["year"] == 2025), "unit_price"] = (
        oi.loc[m_null & (oi["year"] == 2025), "list_price"] * 1.05
    ).round(2)

    # 4. Line-item revenue and cost
    oi["gross_rev"] = oi["quantity"] * oi["unit_price"]
    oi["net_rev"] = oi["gross_rev"] - oi["discount_amount"]
    oi["cogs"] = oi["quantity"] * oi["unit_cost"]

    return orders, oi, products


def analyze_and_plot(orders, oi):
    oi_comp = oi[oi["status"] == "completed"].copy()

    monthly = oi_comp.groupby(["month_num", "year"])["net_rev"].sum().unstack()
    monthly["yoy_pct"] = (monthly[2025] - monthly[2024]) / monthly[2024] * 100

    cat_yr = oi_comp.groupby(["category", "year"])["net_rev"].sum().unstack()
    cat_yr["total"] = cat_yr[2024] + cat_yr[2025]
    cat_yr["yoy_pct"] = (cat_yr[2025] - cat_yr[2024]) / cat_yr[2024] * 100

    m_cat = oi_comp.groupby(["month_num", "category"])["net_rev"].sum().unstack(fill_value=0)
    m_cat_pct = m_cat.div(m_cat.sum(axis=1), axis=0) * 100

    ord_cat = oi[["order_id", "category", "status"]].drop_duplicates(
        subset=["order_id", "category"]
    )
    cat_status = ord_cat.groupby(["category", "status"]).size().unstack(fill_value=0)
    cat_status["total"] = cat_status.sum(axis=1)
    cat_status["return_rate"] = cat_status["returned"] / cat_status["total"] * 100
    cat_status["cancel_rate"] = cat_status["canceled"] / cat_status["total"] * 100

    ord_rev = oi_comp.groupby("order_id")["net_rev"].sum().rename("order_net_rev")
    comp_ord_cat = (
        oi_comp[["order_id", "category"]].drop_duplicates().merge(ord_rev, on="order_id")
    )
    cat_status["order_aov"] = comp_ord_cat.groupby("category")["order_net_rev"].mean()

    print("\n=== ANNUAL REVENUE (COMPLETED ORDERS) ===")
    print(oi_comp.groupby("year")["net_rev"].sum().round(2))
    print("\n=== MONTHLY REVENUE ===")
    print(monthly.round(2))
    print("\n=== CATEGORY REVENUE ===")
    print(cat_yr.sort_values("total", ascending=False).round(2))
    print("\n=== CATEGORY RETURN / CANCEL RATES & ORDER AOV ===")
    print(cat_status[["return_rate", "cancel_rate", "order_aov"]].round(2))

    # Plot styling
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # Chart 1
    fig, ax = plt.subplots(figsize=(10, 4.8), dpi=150)
    ax.plot(range(1, 13), monthly[2024] / 1000, marker="o", color="#7F8C8D", label="2024")
    ax.plot(range(1, 13), monthly[2025] / 1000, marker="o", color="#6B2D8B", linewidth=2.5, label="2025 (+21.2%)")
    ax.fill_between(range(1, 13), monthly[2024] / 1000, monthly[2025] / 1000, color="#6B2D8B", alpha=0.08)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(months)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}K"))
    ax.set_title("Wayfair Monthly Net Merchandise Revenue: 2024 vs. 2025", fontweight="bold")
    ax.legend(frameon=False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("chart1_monthly_revenue.png")
    plt.close()

    # Chart 2
    cat_sorted = cat_yr.sort_values("total")
    y = np.arange(len(cat_sorted))
    fig, ax = plt.subplots(figsize=(9.5, 5), dpi=150)
    ax.barh(y - 0.18, cat_sorted[2024] / 1000, height=0.35, color="#95A5A6", label="2024")
    ax.barh(y + 0.18, cat_sorted[2025] / 1000, height=0.35, color="#6B2D8B", label="2025")
    ax.set_yticks(y)
    ax.set_yticklabels(cat_sorted.index)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}K"))
    ax.set_title("Net Merchandise Revenue by Category (2024 vs. 2025)", fontweight="bold")
    ax.legend(frameon=False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("chart2_category_revenue.png")
    plt.close()

    # Chart 3
    cols = ["Outdoor", "Decor", "Furniture", "Bedding", "Kitchen", "Lighting", "Storage", "Bath"]
    fig, ax = plt.subplots(figsize=(10, 4.8), dpi=150)
    ax.stackplot(range(1, 13), m_cat_pct[cols].T.values, labels=cols, alpha=0.88)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(months)
    ax.set_xlim(1, 12)
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.set_title("Seasonal Shift in Category Mix (% of Monthly Revenue)", fontweight="bold")
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
    plt.tight_layout()
    plt.savefig("chart3_seasonal_mix.png")
    plt.close()

    # Chart 4
    plot_df = cat_status.assign(loss=cat_status["return_rate"] + cat_status["cancel_rate"]).sort_values("loss")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=150)
    ax1.barh(plot_df.index, plot_df["return_rate"], color="#C0392B", label="Returned")
    ax1.barh(plot_df.index, plot_df["cancel_rate"], left=plot_df["return_rate"], color="#F39C12", label="Canceled")
    ax1.xaxis.set_major_formatter(mtick.PercentFormatter())
    ax1.set_title("Return & Cancel Rates by Category", fontweight="bold")
    ax1.legend(frameon=False)

    ax2.scatter(
        cat_status["order_aov"],
        cat_status["return_rate"],
        s=cat_yr.loc[cat_status.index, "total"] / 600,
        color="#6B2D8B",
        alpha=0.8,
        edgecolors="white",
    )
    for cat in cat_status.index:
        ax2.text(
            cat_status.loc[cat, "order_aov"],
            cat_status.loc[cat, "return_rate"] + 0.35,
            cat,
            ha="center",
            fontsize=8,
        )
    ax2.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.set_xlabel("Order AOV")
    ax2.set_ylabel("Return Rate (%)")
    ax2.set_title("Order AOV vs. Return Rate", fontweight="bold")
    ax2.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("chart4_returns_aov.png")
    plt.close()
    print("\nSaved all 4 charts successfully.")


if __name__ == "__main__":
    _, orders_df, order_items_df, products_df = load_and_audit()
    cleaned_orders, cleaned_oi, _ = clean_data(orders_df, order_items_df, products_df)
    analyze_and_plot(cleaned_orders, cleaned_oi)