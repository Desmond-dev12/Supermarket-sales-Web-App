import streamlit as st
import pandas as pd 
import plotly.express as px

# page config = page title
st.set_page_config(page_title='Supermarket Sales Web', layout='wide')

st.markdown("""
<style>
    .header {background-color: #2C3E50;
    color: #FFFFFF;
    padding: 15px;
    border-radius: 10px;
    text-align: center;
        }
</style>
<div class="header">
     <h1>Super Market Sales Dashboard</h1>
     </div>
     """, unsafe_allow_html=True)


@st.cache_data
def load_data(file_path):
    data = pd.read_csv(file_path,encoding="latin1")
    data.columns = data.columns.str.lower().str.strip().str.replace(" ","_")
    data["branch"] = data["branch"].str.strip().replace("", pd.NA)
    data["customer_type"] = data["customer_type"].str.strip().str.title()
    data["customer_type"] = data["customer_type"].replace("", pd.NA)
    data = data.dropna(subset=["branch", "customer_type"])
    data["date"] = pd.to_datetime(data["date"],errors="coerce")
   
    return data

data_path = "supermarket_sales.csv.csv" 
data = load_data(data_path)

st.sidebar.title("👨‍💻 Developer Profile")
st.sidebar.write("*Desmond Pimpong*")
st.sidebar.caption("Data Analyst &  Developer")

st.sidebar.markdown("---")

# Quick links buttons
st.sidebar.subheader("🔗 Links & Portfolio")
st.sidebar.link_button("📂 GitHub Repository", "https://github.com/Desmond-dev12/Supermarket-sales-Wep-App")
st.sidebar.link_button("💼 LinkedIn Profile", "https://linkedin.com/in/desmond-pimpong-563899433")

st.sidebar.markdown("---")

# Tech stack breakdown
st.sidebar.subheader("🛠️ Built With")
st.sidebar.text("• Python 3.10+\n• Streamlit\n• Pandas & Plotly")
st.sidebar.header("Filters")
selected_branch = st.sidebar.multiselect(
    "select Branch", options= data["branch"].unique(),default=data["branch"].unique()
)

selected_product = st.sidebar.multiselect(
    "select Product line", options= data["product_line"].unique(),default=data["product_line"].unique()
)


selected_customer = st.sidebar.multiselect(
    "select Customer_type", options= data["customer_type"].unique(),default=data["customer_type"].unique()
)

min_date = data["date"].min().date()
max_date = data["date"].max().date()
  
selected_date = st.sidebar.date_input(
    "selected date range",
    value = (min_date, max_date),
    min_value= min_date,
    max_value= max_date
)
if not selected_date or len(selected_date) !=2:
    st.warning("Please select a valid date range")
    st.stop()


filtered_data = data[(data["branch"].isin(
selected_branch))&


(data["product_line"].isin(
selected_product))&


(data["customer_type"].isin(
selected_customer))&


(data["date"] >= pd.to_datetime(selected_date[0]))&


(data["date"] <= pd.to_datetime(selected_date[1]))
]
            

if filtered_data.empty:
    st.warning("No Data found for the filters")
    st.stop()




filtered_data["total"] = filtered_data["total"].round(2)
filtered_data["gross_income"] = filtered_data["gross_income"].round(2)
filtered_data["rating"] = filtered_data["rating"].round(2)
filtered_data["quantity"] = filtered_data["quantity"].round(2)
data["tax_5%"] = data["tax_5%"].round(2)
total_sales = filtered_data["total"].sum()
gross_income = filtered_data["gross_income"].sum()
total_quantity = filtered_data["quantity"].sum()
avg_rating = filtered_data["rating"].mean()


st.subheader("Key Metrics")
col1,col2,col3,col4 = st.columns(4)
with col1:
    st.metric(label="Total_Sales", value=f"${total_sales:,.2f}")

with col2:
    st.metric(label="Gross Income", value=f"${gross_income:,.2f}")

with col3:
    st.metric(label="Total Quantity", value=f"{total_quantity:,.0f}")

with col4:
    st.metric(label="Average Rating", value=f"{avg_rating:,.1f}")



sales_by_branch = filtered_data.groupby("branch")["total"].sum().reset_index()
sales_by_branch["total"] = sales_by_branch["total"].round(1)
fig_branch = px.bar(
    sales_by_branch,
    title="Total Sales by Branch",
    x="branch",
    y="total",
    text="total",
    color="branch"
)


sales_by_product = filtered_data.groupby("product_line")["total"].sum().reset_index()
avg_rating_by_product = filtered_data.groupby("product_line")["rating"].mean().reset_index()

sales_by_product["total"] = sales_by_product["total"].round(1)

avg_rating_by_product["rating"] = avg_rating_by_product["rating"].round(2)


fig_product_sales = px.bar(
    sales_by_product, x="product_line",
                      y="total",
            orientation="v",
                 title="sales by product line",
                 text="total",
 color_discrete_sequence=px.colors.sequential.Plasma
)
fig_product_sales.update_layout(showlegend=False, height=500)
fig_product_sales.update_layout(xaxis=dict(tickangle=-60),
 margin=dict(b=100, t=40,))



fig_product_rating = px.bar(
    avg_rating_by_product, x="product_line",
                           y="rating",
                     title="Average Rating by Product Line",
                     text="rating",
                     color="product_line",
                     color_discrete_sequence=px.colors.sequential.Viridis
)
fig_product_rating.update_layout(showlegend=False, height=500)
fig_product_rating.update_layout(xaxis=dict(tickangle=-45),
 margin=dict(b=100, t=40,))



sales_by_customer = filtered_data.groupby("customer_type")["total"].sum().reset_index()
sales_by_payment = filtered_data.groupby("payment")["total"].sum().reset_index()
sales_trend = filtered_data.groupby("date")["total"].sum().reset_index()


fig_sales_by_customer = px.pie(
                               sales_by_customer, names="customer_type",
                               values="total",
                              title="Sales Distribution by Customer Type",
                              color="customer_type",
                              hole=0.4,
                              color_discrete_sequence=px.colors.sequential.Teal
)


fig_payment_sales = px.pie(sales_by_payment,
                           names="payment",
                           values="total",
                           title="Sales Distribution by Payment Method",
                           color="payment",
                           hole=0.4,
                           color_discrete_sequence=px.colors.sequential.Plasma)


fig_sales_trend = px.line(sales_trend,
                         x="date",
                         y="total",
                         title="Daily Sales Trend",
                         markers=True,
                         color_discrete_sequence=["#2C3E50"]
                          )


tab1, tab2, tab3 = st.tabs(["**Data Overview**", "**Sales Analytics**", "**Summary**"])
with tab1:
    st.dataframe(filtered_data.head(7))
with tab2:
    st.plotly_chart(fig_branch, use_container_width=True)
    st.plotly_chart(fig_product_sales, use_container_width=True)
    st.plotly_chart(fig_product_rating, use_container_width=True)
    st.plotly_chart(fig_sales_by_customer, use_container_width=True)
    st.plotly_chart(fig_payment_sales, use_container_width=True)
    st.plotly_chart(fig_sales_trend, use_container_width=True)    

with tab3:
    st.divider()
    col1,col2,col3 = st.columns(3)
    with col1:
        st.markdown("**GitHub Repository**")
        st.markdown("[**GitHub Connect**](https://github.com/Desmond-dev12/Supermarket-sales-Wep-App)")
    with col2:
        st.markdown("**Linkedin Profile**")
        st.markdown("[**LinkedIn Connect**](https://www.linkedin.com/in/desmond-pimpong-563899433/)")

st.divider()

st.info("Click here to view Executive Summary")
with st.expander("Executive Summary & Business Insights"):
    top_branch = sales_by_branch.loc[sales_by_branch["total"].idxmax()]
    lowest_branch = sales_by_branch.loc[sales_by_branch["total"].idxmin()]
    top_product = sales_by_product.loc[sales_by_product["total"].idxmax()]
    lowest_rated_product = avg_rating_by_product.loc[
        avg_rating_by_product["rating"].idxmin()
    ]
    top_rated_product = avg_rating_by_product.loc[
        avg_rating_by_product["rating"].idxmax()
    ]

    customer_shares = (
        sales_by_customer.assign(
            share=sales_by_customer["total"] / sales_by_customer["total"].sum() * 100
        )
        .sort_values("total", ascending=False)
    )
    customer_mix_summary = ", ".join(
        f"{row.customer_type}: {row.share:.1f}%"
        for row in customer_shares.itertuples()
    )

    payment_shares = (
        sales_by_payment.assign(
            share=sales_by_payment["total"] / sales_by_payment["total"].sum() * 100
        )
        .sort_values("total", ascending=False)
    )
    payment_mix_summary = ", ".join(
        f"{row.payment}: {row.share:.1f}%"
        for row in payment_shares.itertuples()
    )

    peak_sales = sales_trend.loc[sales_trend["total"].idxmax()]
    lowest_sales_day = sales_trend.loc[sales_trend["total"].idxmin()]
    if len(sales_by_branch) > 1:
        branch_insight = (
            f"Branch **{lowest_branch['branch']}** has the lowest "
            f"(${lowest_branch['total']:,.1f}), a difference of "
            f"**${top_branch['total'] - lowest_branch['total']:,.1f}**."
        )
        branch_recommendation = (
            f"Compare how Branch **{top_branch['branch']}** operates with "
            f"**{lowest_branch['branch']}** before changing staffing or stock. "
            "The branch chart shows sales totals, not profit or sales per customer."
        )
    else:
        branch_insight = "It is the only branch in the current selection."
        branch_recommendation = (
            "Compare this branch with the other branches by clearing or changing "
            "the branch filter before making staffing or stock decisions."
        )

    st.markdown(f"""
All findings below use the branches, products, customer types, and dates currently
selected in the sidebar. Sales is the value of purchases shown in the charts, not profit.

### What the charts show

* **Branch sales:** Branch **{top_branch['branch']}** has the highest sales
  (**${top_branch['total']:,.1f}**).
  {branch_insight}
* **Product sales and ratings:** **{top_product['product_line']}** brings in the most
  sales (**${top_product['total']:,.1f}**). The highest average customer rating is for
  **{top_rated_product['product_line']}** (**{top_rated_product['rating']:.2f} out of 10**);
  the lowest is for **{lowest_rated_product['product_line']}**
  (**{lowest_rated_product['rating']:.2f} out of 10**). Sales and ratings measure
  different things, so the top seller is not necessarily the best-rated product.
* **Customer sales mix:** {customer_mix_summary}. These percentages are each customer
  type's share of sales dollars, not its share of customer visits.
* **Payment sales mix:** {payment_mix_summary}. These percentages are each payment
  method's share of sales dollars, not the number of transactions.
* **Daily sales:** The highest sales day is **{peak_sales['date'].strftime('%B %d, %Y')}**
  (**${peak_sales['total']:,.2f}**); the lowest is
  **{lowest_sales_day['date'].strftime('%B %d, %Y')}**
  (**${lowest_sales_day['total']:,.2f}**). These are daily totals in the selected date
  range, as shown in the Daily Sales Trend chart.

### Recommended actions

* {branch_recommendation}
* Keep an eye on availability for **{top_product['product_line']}**. For
  **{lowest_rated_product['product_line']}**, review customer feedback and product
  presentation before changing its price or assortment.
* If you want to grow the smaller customer group, test a focused offer and compare
  sales afterward with the customer mix chart; do not treat sales share as customer
  count.
* Keep **{payment_shares.iloc[0]['payment']}** convenient for customers. Check for
  checkout issues before investing in campaigns to change payment preferences.
* Use the daily sales peaks as a prompt to review staffing and promotions, but look
  for the same pattern across multiple weeks before making a lasting schedule change.
""")

