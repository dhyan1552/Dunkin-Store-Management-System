
import streamlit as st
from streamlit_option_menu import option_menu
from database import run_query
from customer_management import customer_management
# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Dunkin' Management System",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# DUNKIN' THEME AND CUSTOM CSS
# ==========================================

st.markdown("""
<style>

    .stApp {
        background-color: #101014;
    }

    [data-testid="stSidebar"] {
        background-color: #1E1E26;
        border-right: 3px solid #DA1884;
    }

    [data-testid="stSidebar"] h1 {
        color: #FF671F;
    }

    h1 {
        color: #FF671F !important;
        font-weight: 800 !important;
    }

    h2, h3 {
        color: #FAFAFA !important;
    }

    [data-testid="stMetric"] {
        background-color: #1E1E26;
        border: 1px solid #FF671F;
        padding: 22px;
        border-radius: 14px;
        min-height: 125px;
    }

    [data-testid="stMetric"]:hover {
        border-color: #DA1884;
        box-shadow: 0 0 15px #DA188430;
    }

    [data-testid="stMetricValue"] {
        color: #FF671F;
        font-weight: 700;
    }

    [data-testid="stMetricLabel"] {
        color: #FFFFFF;
    }

    .stButton > button,
    .stDownloadButton > button {
        background-color: #DA1884;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background-color: #FF671F;
        color: white;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #383840;
        border-radius: 10px;
    }

    .brand-title {
        font-size: 36px;
        font-weight: 900;
        letter-spacing: -1px;
        margin-bottom: 0px;
    }

    .brand-subtitle {
        color: #AAAAAA;
        font-size: 12px;
        letter-spacing: 2px;
        margin-bottom: 25px;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

</style>
""", unsafe_allow_html=True)

# ==========================================
# DATABASE TABLE MAPPING
# ==========================================

tables = {
    "Categories": "categories",
    "Customers": "customers",
    "Employee Shifts": "employee_shifts",
    "Employees": "employees",
    "Inventory": "inventory",
    "Order Items": "order_items",
    "Orders": "orders",
    "Product Recipes": "product_recipes",
    "Products": "products",
    "Purchase Order Items": "purchase_order_items",
    "Purchase Orders": "purchase_orders",
    "Suppliers": "suppliers"
}

# ==========================================
# LEFT NAVIGATION SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
        <div class="brand-title">
            <span style="color:#FF671F;">DUN</span><span
            style="color:#DA1884;">KIN'</span>
        </div>
        <div class="brand-subtitle">
            STORE MANAGEMENT SYSTEM
        </div>
    """, unsafe_allow_html=True)

    selected = option_menu(
        menu_title="Navigation",
        options=[
            "Dashboard",
            "Reports",
            "Categories",
            "Customers",
            "Employee Shifts",
            "Employees",
            "Inventory",
            "Order Items",
            "Orders",
            "Product Recipes",
            "Products",
            "Purchase Order Items",
            "Purchase Orders",
            "Suppliers"
        ],
        icons=[
            "speedometer2",
            "bar-chart-line",
            "grid",
            "people",
            "calendar-week",
            "person-badge",
            "box-seam",
            "list-check",
            "cart3",
            "cup-hot",
            "bag",
            "clipboard-data",
            "receipt",
            "truck"
        ],
        menu_icon="list",
        default_index=0,
        orientation="vertical",
        styles={
            "container": {
                "padding": "0px",
                "background-color": "#1E1E26"
            },
            "icon": {
                "color": "#FF671F",
                "font-size": "17px"
            },
            "nav-link": {
                "font-size": "14px",
                "text-align": "left",
                "margin": "3px",
                "color": "#FFFFFF",
                "padding": "10px",
                "--hover-color": "#33333D"
            },
            "nav-link-selected": {
                "background-color": "#DA1884",
                "color": "#FFFFFF",
                "font-weight": "bold"
            },
            "menu-title": {
                "color": "#FFFFFF"
            }
        }
    )

    st.divider()

    try:
        run_query("SELECT 1 AS connection_test")
        st.success("Database Connected")
    except Exception:
        st.error("Database Disconnected")

    st.caption("University SQL Server")
    st.caption("INFS 3770 | Group 4")
    st.caption("Academic Demonstration")

# ==========================================
# DASHBOARD PAGE
# ==========================================

def dashboard():

    st.title("☕ DUNKIN' | Store Management System")
    st.caption(
        "INFS 3770 • Group 4 • Business Intelligence • Synthetic Data"
    )

    st.header("Store Overview")

    orders = run_query(
        "SELECT COUNT(*) AS total FROM dbo.orders"
    ).iloc[0, 0]

    customers = run_query(
        "SELECT COUNT(*) AS total FROM dbo.customers"
    ).iloc[0, 0]

    employees = run_query(
        "SELECT COUNT(*) AS total FROM dbo.employees"
    ).iloc[0, 0]

    products = run_query(
        "SELECT COUNT(*) AS total FROM dbo.products"
    ).iloc[0, 0]

    inventory = run_query(
        "SELECT COUNT(*) AS total FROM dbo.inventory"
    ).iloc[0, 0]

    revenue = run_query("""
        SELECT COALESCE(
            SUM(oi.quantity * oi.unit_price), 0
        ) AS revenue
        FROM dbo.order_items oi
        JOIN dbo.orders o
            ON oi.order_id = o.order_id
        WHERE o.order_status = 'Completed'
    """).iloc[0, 0]

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Revenue", f"${revenue:,.2f}")
    c2.metric("Total Orders", f"{orders:,}")
    c3.metric("Total Customers", f"{customers:,}")

    c4, c5, c6 = st.columns(3)

    c4.metric("Employees", f"{employees:,}")
    c5.metric("Products", f"{products:,}")
    c6.metric("Inventory Items", f"{inventory:,}")

    st.divider()

    # DAILY SALES

    st.subheader("Daily Sales Performance")

    sales = run_query("""
        SELECT
            CAST(o.order_date AS DATE) AS sales_date,
            SUM(oi.quantity * oi.unit_price) AS revenue
        FROM dbo.orders o
        JOIN dbo.order_items oi
            ON o.order_id = oi.order_id
        WHERE o.order_status = 'Completed'
        GROUP BY CAST(o.order_date AS DATE)
        ORDER BY sales_date
    """)

    sales["revenue"] = sales["revenue"].astype(float)

    st.line_chart(
        sales,
        x="sales_date",
        y="revenue",
        color="#FF671F"
    )

    st.divider()

    # BEST SELLING PRODUCTS

    st.subheader("Top 10 Best-Selling Products")

    top_products = run_query("""
        SELECT TOP 10
            p.product_name,
            SUM(oi.quantity) AS units_sold
        FROM dbo.order_items oi
        JOIN dbo.products p
            ON oi.product_id = p.product_id
        JOIN dbo.orders o
            ON oi.order_id = o.order_id
        WHERE o.order_status = 'Completed'
        GROUP BY p.product_name
        ORDER BY units_sold DESC
    """)

    st.bar_chart(
        top_products,
        x="product_name",
        y="units_sold",
        color="#DA1884"
    )

    st.divider()

    # RECENT ORDERS

    st.subheader("Recent Orders")

    recent_orders = run_query("""
        SELECT TOP 20 *
        FROM dbo.orders
        ORDER BY order_date DESC
    """)

    st.dataframe(
        recent_orders,
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# REPORTS PAGE
# ==========================================

def reports():

    st.title("📊 Business Intelligence Reports")

    st.caption(
        "Analyze sales, payments, inventory and purchasing."
    )

    report = st.selectbox(
        "Select a Report",
        [
            "Daily Sales Revenue",
            "Best-Selling Products",
            "Order Status Summary",
            "Order Type Analysis",
            "Payment Method Analysis",
            "Low Stock Inventory",
            "Customer Loyalty Points",
            "Supplier Costs",
            "Purchase Order Summary",
            "Employee Order Performance"
        ]
    )

    queries = {

        "Daily Sales Revenue": """
            SELECT
                CAST(o.order_date AS DATE) AS sales_date,
                SUM(oi.quantity * oi.unit_price) AS revenue
            FROM dbo.orders o
            JOIN dbo.order_items oi
                ON o.order_id = oi.order_id
            WHERE o.order_status = 'Completed'
            GROUP BY CAST(o.order_date AS DATE)
            ORDER BY sales_date
        """,

        "Best-Selling Products": """
            SELECT
                p.product_name,
                SUM(oi.quantity) AS units_sold,
                SUM(oi.quantity * oi.unit_price) AS revenue
            FROM dbo.order_items oi
            JOIN dbo.products p
                ON oi.product_id = p.product_id
            JOIN dbo.orders o
                ON oi.order_id = o.order_id
            WHERE o.order_status = 'Completed'
            GROUP BY p.product_name
            ORDER BY units_sold DESC
        """,

        "Order Status Summary": """
            SELECT
                order_status,
                COUNT(*) AS total_orders
            FROM dbo.orders
            GROUP BY order_status
        """,

        "Order Type Analysis": """
            SELECT
                order_type,
                COUNT(*) AS total_orders
            FROM dbo.orders
            GROUP BY order_type
        """,

        "Payment Method Analysis": """
            SELECT
                payment_method,
                COUNT(*) AS total_orders
            FROM dbo.orders
            WHERE order_status = 'Completed'
            GROUP BY payment_method
        """,

        "Low Stock Inventory": """
            SELECT *
            FROM dbo.inventory
            WHERE on_hand <= reorder_level
            ORDER BY on_hand
        """,

        "Customer Loyalty Points": """
            SELECT TOP 20
                customer_id,
                loyalty_points
            FROM dbo.customers
            ORDER BY loyalty_points DESC
        """,

        "Supplier Costs": """
            SELECT
                po.supplier_id,
                COUNT(DISTINCT po.po_id) AS purchase_orders,
                SUM(poi.quantity * poi.unit_cost) AS total_cost
            FROM dbo.purchase_orders po
            JOIN dbo.purchase_order_items poi
                ON po.po_id = poi.po_id
            WHERE po.status = 'Received'
            GROUP BY po.supplier_id
            ORDER BY total_cost DESC
        """,

        "Purchase Order Summary": """
            SELECT
                status,
                COUNT(*) AS total_purchase_orders
            FROM dbo.purchase_orders
            GROUP BY status
        """,

        "Employee Order Performance": """
            SELECT
                employee_id,
                COUNT(*) AS total_orders
            FROM dbo.orders
            WHERE employee_id IS NOT NULL
                AND order_status = 'Completed'
            GROUP BY employee_id
            ORDER BY total_orders DESC
        """
    }

    data = run_query(queries[report])

    st.subheader(report)

    st.metric("Records Returned", len(data))

    if not data.empty:

        if report == "Daily Sales Revenue":

            data["revenue"] = data["revenue"].astype(float)

            st.line_chart(
                data,
                x="sales_date",
                y="revenue",
                color="#FF671F"
            )

        elif report == "Best-Selling Products":

            st.bar_chart(
                data,
                x="product_name",
                y="units_sold",
                color="#DA1884"
            )

        elif report in [
            "Order Status Summary",
            "Order Type Analysis",
            "Payment Method Analysis",
            "Purchase Order Summary",
            "Employee Order Performance",
            "Customer Loyalty Points"
        ]:

            chart_data = data.copy()

            chart_data.iloc[:, 0] = (
                chart_data.iloc[:, 0].astype(str)
            )

            st.bar_chart(
                chart_data,
                x=data.columns[0],
                y=data.columns[1],
                color="#DA1884"
            )

        elif report == "Supplier Costs":

            chart_data = data.copy()

            chart_data["supplier_id"] = (
                chart_data["supplier_id"].astype(str)
            )

            chart_data["total_cost"] = (
                chart_data["total_cost"].astype(float)
            )

            st.bar_chart(
                chart_data,
                x="supplier_id",
                y="total_cost",
                color="#FF671F"
            )

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Report CSV",
        data=data.to_csv(index=False),
        file_name=report.lower().replace(" ", "_") + ".csv",
        mime="text/csv"
    )

# ==========================================
# DATABASE TABLE PAGES
# ==========================================

def show_table(page_name):

    table_name = tables[page_name]

    st.title(page_name)

    st.caption(
        f"Dunkin' Management System | dbo.{table_name}"
    )

    data = run_query(
        f"SELECT * FROM dbo.[{table_name}]"
    )

    c1, c2 = st.columns(2)

    c1.metric("Total Records", f"{len(data):,}")
    c2.metric("Total Columns", len(data.columns))

    st.divider()

    search = st.text_input(
        "Search Records",
        placeholder="Enter a keyword to search..."
    )

    filtered = data.copy()

    if search:

        matches = data.astype(str).apply(
            lambda column: column.str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ).any(axis=1)

        filtered = data[matches]

    st.caption(
        f"Showing {len(filtered):,} of {len(data):,} records"
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
        height=500
    )

    st.download_button(
        label=f"Download {page_name} CSV",
        data=filtered.to_csv(index=False),
        file_name=f"{table_name}.csv",
        mime="text/csv"
    )


# PAGE ROUTING

try:
    if selected == "Dashboard":
        dashboard()

    elif selected == "Reports":
        reports()

    elif selected == "Customers":
        customer_management()

    elif selected in tables:
        show_table(selected)

except Exception as e:
    st.error(f"Application error: {e}")


# FOOTER

st.divider()

st.markdown("""
    <div style="
        text-align:center;
        color:#888888;
        font-size:12px;
        padding:15px;
    ">
        <span style="color:#FF671F;font-weight:bold;">
            DUNKIN'
        </span>
        <span style="color:#DA1884;">
            MANAGEMENT SYSTEM
        </span>
        <br>
        INFS 3770 | Group 4 | University of Toledo
        <br>
        Academic Project - Synthetic Data
    </div>
""", unsafe_allow_html=True)

