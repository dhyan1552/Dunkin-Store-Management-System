
import streamlit as st
import pandas as pd
from database import run_query, execute_query


def customer_management():

    st.title("👥 Customer Management")
    st.caption("DUNKIN' | Customer Relationship Management")

    customers = run_query("""
        SELECT *
        FROM dbo.customers
        ORDER BY customer_id DESC
    """)

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Customers", len(customers))
    c2.metric(
        "Total Loyalty Points",
        f"{customers['loyalty_points'].sum():,.0f}"
    )
    c3.metric(
        "Average Loyalty Points",
        f"{customers['loyalty_points'].mean():,.0f}"
        if not customers.empty else "0"
    )

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "👥 View Customers",
        "➕ Add Customer",
        "✏️ Edit Customer",
        "📋 Purchase History"
    ])

    # ======================================
    # VIEW CUSTOMERS
    # ======================================

    with tab1:

        search = st.text_input(
            "Search Customers",
            placeholder="Search by name, email or phone"
        )

        filtered = customers.copy()

        if search:

            matches = customers.astype(str).apply(
                lambda col: col.str.contains(
                    search,
                    case=False,
                    regex=False,
                    na=False
                )
            ).any(axis=1)

            filtered = customers[matches]

        st.caption(f"Showing {len(filtered)} customers")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
            height=450
        )

        st.download_button(
            "Download Customer Records",
            data=filtered.to_csv(index=False),
            file_name="customers.csv",
            mime="text/csv"
        )

    # ======================================
    # ADD CUSTOMER
    # ======================================

    with tab2:

        st.subheader("Register New Customer")

        with st.form("add_customer", clear_on_submit=True):

            c1, c2 = st.columns(2)

            first_name = c1.text_input("First Name")
            last_name = c2.text_input("Last Name")

            email = c1.text_input("Email Address")
            phone = c2.text_input("Phone Number")

            st.caption("New customers start with 0 loyalty points.")

            submitted = st.form_submit_button(
                "Register Customer",
                use_container_width=True
            )

            if submitted:

                if not first_name.strip() or not last_name.strip():

                    st.error("First and last names are required.")

                elif not email.strip() or "@" not in email:

                    st.error("Enter a valid email address.")

                else:

                    try:

                        existing = run_query("""
                            SELECT customer_id
                            FROM dbo.customers
                            WHERE email = ?
                        """, (email.strip(),))

                        if not existing.empty:

                            st.error("This email is already registered.")

                        else:

                            execute_query("""
                                INSERT INTO dbo.customers
                                (
                                    first_name,
                                    last_name,
                                    email,
                                    phone,
                                    loyalty_points,
                                    created_at
                                )
                                VALUES (?, ?, ?, ?, 0, GETDATE())
                            """, (
                                first_name.strip(),
                                last_name.strip(),
                                email.strip(),
                                phone.strip() or None
                            ))

                            st.session_state["customer_message"] = (
                                "Customer registered successfully!"
                            )

                            st.rerun()

                    except Exception as e:

                        st.error(f"Unable to register customer: {e}")

    # ======================================
    # EDIT CUSTOMER
    # ======================================

    with tab3:

        st.subheader("Update Customer Information")

        if customers.empty:

            st.info("No customers available.")

        else:

            customer_options = {
                int(row["customer_id"]):
                f"{row['customer_id']} - "
                f"{row['first_name']} {row['last_name']}"
                for _, row in customers.iterrows()
            }

            selected_id = st.selectbox(
                "Select Customer",
                options=list(customer_options.keys()),
                format_func=lambda x: customer_options[x],
                key="edit_customer_id"
            )

            customer = customers[
                customers["customer_id"] == selected_id
            ].iloc[0]

            def clean(value):
                return "" if pd.isna(value) else str(value)

            with st.form(f"edit_customer_{selected_id}"):

                c1, c2 = st.columns(2)

                first_name = c1.text_input(
                    "First Name",
                    value=clean(customer["first_name"])
                )

                last_name = c2.text_input(
                    "Last Name",
                    value=clean(customer["last_name"])
                )

                email = c1.text_input(
                    "Email Address",
                    value=clean(customer["email"])
                )

                phone = c2.text_input(
                    "Phone Number",
                    value=clean(customer["phone"])
                )

                st.metric(
                    "Current Loyalty Points",
                    clean(customer["loyalty_points"])
                )

                updated = st.form_submit_button(
                    "Save Changes",
                    use_container_width=True
                )

                if updated:

                    if not first_name.strip() or not last_name.strip():

                        st.error("Customer names are required.")

                    elif not email.strip() or "@" not in email:

                        st.error("Enter a valid email address.")

                    else:

                        try:

                            duplicate = run_query("""
                                SELECT customer_id
                                FROM dbo.customers
                                WHERE email = ?
                                AND customer_id <> ?
                            """, (email.strip(), selected_id))

                            if not duplicate.empty:

                                st.error("Email belongs to another customer.")

                            else:

                                execute_query("""
                                    UPDATE dbo.customers
                                    SET first_name = ?,
                                        last_name = ?,
                                        email = ?,
                                        phone = ?
                                    WHERE customer_id = ?
                                """, (
                                    first_name.strip(),
                                    last_name.strip(),
                                    email.strip(),
                                    phone.strip() or None,
                                    selected_id
                                ))

                                st.session_state["customer_message"] = (
                                    "Customer updated successfully!"
                                )

                                st.rerun()

                        except Exception as e:

                            st.error(f"Update failed: {e}")

    # ======================================
    # PURCHASE HISTORY
    # ======================================

    with tab4:

        st.subheader("Customer Purchase History")

        if customers.empty:

            st.info("No customers available.")

        else:

            history_options = {
                int(row["customer_id"]):
                f"{row['customer_id']} - "
                f"{row['first_name']} {row['last_name']}"
                for _, row in customers.iterrows()
            }

            customer_id = st.selectbox(
                "Select Customer",
                options=list(history_options.keys()),
                format_func=lambda x: history_options[x],
                key="history_customer_id"
            )

            history = run_query("""
                SELECT
                    o.order_id,
                    o.order_date,
                    o.order_type,
                    o.payment_method,
                    o.order_status,
                    COALESCE(
                        SUM(oi.quantity * oi.unit_price), 0
                    ) AS order_total
                FROM dbo.orders o
                LEFT JOIN dbo.order_items oi
                    ON o.order_id = oi.order_id
                WHERE o.customer_id = ?
                GROUP BY
                    o.order_id,
                    o.order_date,
                    o.order_type,
                    o.payment_method,
                    o.order_status
                ORDER BY o.order_date DESC
            """, (customer_id,))

            completed = history[
                history["order_status"] == "Completed"
            ]

            total_spent = completed["order_total"].sum()

            c1, c2, c3 = st.columns(3)

            c1.metric("Total Orders", len(history))
            c2.metric("Completed Orders", len(completed))
            c3.metric("Total Spent", f"${total_spent:,.2f}")

            if history.empty:

                st.info("No purchase history found.")

            else:

                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "Download Purchase History",
                    data=history.to_csv(index=False),
                    file_name=f"customer_{customer_id}_orders.csv",
                    mime="text/csv"
                )

    if "customer_message" in st.session_state:

        st.success(
            st.session_state.pop("customer_message")
        )
