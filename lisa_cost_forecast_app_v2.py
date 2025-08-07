# LISA Solutions Tech Cost Forecast Dashboard Generator
# Streamlit app version — interactive forecasting dashboard with UI

import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(page_title='LISA Cost Forecast Dashboard', layout='wide')

st.title("LISA Solutions - Tech Cost Forecast Dashboard")
st.markdown("Use the sliders below to estimate infrastructure and staffing costs based on your growth scenario.")

with st.expander("ℹ️ What do these inputs mean? Click to view manual"):
    st.markdown("""
    **General Assumptions**  
    - **Starting/Ending Customers**: Number of B2B customers using LISA’s platform in 2025 and 2030. Grows linearly.
    - **Vehicles per Customer**: Average fleet size per customer. Only micromobility vehicles considered.
    - **Avg. Rides per Vehicle per Day**: For ride volume estimation and payment-linked services.
    - **Avg. Riders per Vehicle**: Used to estimate monthly active end users, which impacts auth and support costs.

    **Per-Unit Monthly Costs (€)**  
    These are recurring monthly costs driven by platform usage:
    - **Compute**: Cost to run backend services (e.g. APIs, orchestration).
    - **Database**: Managed PostgreSQL cost for ride data, user data, etc.
    - **BigQuery**: Cost of running fleet analytics, reporting, historical queries.
    - **Streaming**: Cost of ingesting telemetry and event messages (via Pub/Sub).
    - **Logging**: Cost of log storage and monitoring tools.
    - **Authentication per Rider**: Firebase cost for managing end-user sign-in and token handling (after free tier).
    - **Support per Rider**: Cost for Intercom-type end-user support.

    **Staffing Assumptions**  
    - **Support Staff per Customer**: How many customer-facing staff are needed per operator.
    - **DevOps per 100k Vehicles**: Backend engineers needed to maintain infrastructure.
    - **Monthly Cost**: Enter expected salary + overhead per staff role.
    """)

# Sidebar inputs
st.sidebar.header("General Assumptions")
start_year = 2025
end_year = 2030
years = list(range(start_year, end_year + 1))
n_years = len(years)

starting_customers = st.sidebar.number_input("Starting Customers (2025)", value=17, min_value=1)
ending_customers = st.sidebar.number_input("Ending Customers (2030)", value=205, min_value=starting_customers)
vehicles_per_customer = st.sidebar.number_input("Vehicles per Customer", value=2000)
avg_rides_per_vehicle_per_day = st.sidebar.number_input("Avg. Rides per Vehicle per Day", value=1.0)
avg_riders_per_vehicle = st.sidebar.number_input("Avg. Riders per Vehicle", value=5)

st.sidebar.header("Per-Unit Monthly Costs (€)")
per_vehicle_compute_cost = st.sidebar.number_input("Compute per Vehicle", value=0.05)
per_vehicle_db_cost = st.sidebar.number_input("Database per Vehicle", value=0.01)
per_vehicle_bq_cost = st.sidebar.number_input("BigQuery per Vehicle", value=0.005)
per_vehicle_streaming_cost = st.sidebar.number_input("Streaming per Vehicle", value=0.001)
per_vehicle_logging_cost = st.sidebar.number_input("Logging per Vehicle", value=0.002)
per_user_auth_cost = st.sidebar.number_input("Authentication per Rider", value=0.0032)
per_user_support_cost = st.sidebar.number_input("Support per Rider", value=0.002)

st.sidebar.header("Staffing Assumptions")
support_staff_ratio_per_customer = st.sidebar.number_input("Support Staff per Customer", value=0.25)
devops_staff_ratio_per_100k_vehicles = st.sidebar.number_input("DevOps Staff per 100k Vehicles", value=2)
support_staff_cost = st.sidebar.number_input("Monthly Support Staff Cost (€)", value=5000)
devops_staff_cost = st.sidebar.number_input("Monthly DevOps Staff Cost (€)", value=8000)

# Projections
customers = np.linspace(starting_customers, ending_customers, n_years).astype(int)
vehicles = customers * vehicles_per_customer
users = vehicles * avg_riders_per_vehicle

compute_cost = vehicles * per_vehicle_compute_cost
db_cost = vehicles * per_vehicle_db_cost
bq_cost = vehicles * per_vehicle_bq_cost
stream_cost = vehicles * per_vehicle_streaming_cost
logging_cost = vehicles * per_vehicle_logging_cost
auth_cost = users * per_user_auth_cost
user_support_cost = users * per_user_support_cost

support_staff = np.ceil(customers * support_staff_ratio_per_customer)
devops_staff = np.ceil(vehicles / 100_000 * devops_staff_ratio_per_100k_vehicles)
support_cost_total = support_staff * support_staff_cost
devops_cost_total = devops_staff * devops_staff_cost

# DataFrame
forecast = pd.DataFrame({
    'Year': years,
    'Customers': customers,
    'Vehicles': vehicles,
    'Users': users,
    'Compute (€)': compute_cost,
    'Database (€)': db_cost,
    'BigQuery (€)': bq_cost,
    'Streaming (€)': stream_cost,
    'Logging (€)': logging_cost,
    'Authentication (€)': auth_cost,
    'User Support (€)': user_support_cost,
    'Support Staff (#)': support_staff,
    'DevOps Staff (#)': devops_staff,
    'Support Staff Cost (€)': support_cost_total,
    'DevOps Staff Cost (€)': devops_cost_total
})

forecast['Total Infra Cost (€)'] = forecast[[
    'Compute (€)', 'Database (€)', 'BigQuery (€)', 'Streaming (€)', 'Logging (€)',
    'Authentication (€)', 'User Support (€)', 'Support Staff Cost (€)', 'DevOps Staff Cost (€)'
]].sum(axis=1)

# Outputs
st.subheader("Forecast Table")
st.dataframe(forecast.style.format(thousands=",", precision=0), use_container_width=True)

st.subheader("Total Infrastructure Cost Over Time")
chart = alt.Chart(forecast).mark_line(point=True).encode(
    x='Year:O',
    y='Total Infra Cost (€):Q',
    tooltip=['Year', 'Total Infra Cost (€)']
).properties(width=900, height=400)
st.altair_chart(chart, use_container_width=True)

st.caption("App created for forecasting scalable cloud infrastructure and staffing costs for LISA Solutions.")
