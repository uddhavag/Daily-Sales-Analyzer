import streamlit as st
import pandas as pd
from datetime import date

def initialize_session_state():
    if "sales_data" not in st.session_state:
        st.session_state.sales_data = []
    if "last_deleted" not in st.session_state:
        st.session_state.last_deleted = None
    if "edit_index" not in st.session_state:
        st.session_state.edit_index = None  # None means no edit ongoing

def add_sale(product, quantity, price):
    if not product.strip():
        st.warning("Product name cannot be empty.")
        return False
    st.session_state.sales_data.append({
        "Product": product.strip(),
        "Quantity": quantity,
        "Price": price,
        "Revenue": quantity * price
    })
    return True

def update_sale(index, product, quantity, price):
    st.session_state.sales_data[index]["Product"] = product.strip()
    st.session_state.sales_data[index]["Quantity"] = quantity
    st.session_state.sales_data[index]["Price"] = price
    st.session_state.sales_data[index]["Revenue"] = quantity * price

def delete_sale(index):
    st.session_state.last_deleted = st.session_state.sales_data.pop(index)

def undo_delete():
    if st.session_state.last_deleted:
        st.session_state.sales_data.append(st.session_state.last_deleted)
        st.session_state.last_deleted = None
        st.success("Last deleted entry restored.")
    else:
        st.info("No deleted entry to restore.")

def main():
    st.set_page_config(page_title="Supermarket Sales Analyzer", layout="wide")
    st.title("Supermarket Daily Sales Analyzer")

    initialize_session_state()

    # Undo delete button top right
    undo_col, _ = st.columns([1, 9])
    with undo_col:
        if st.button("Undo Last Delete"):
            undo_delete()

    # --- Add / Edit Sale Form ---
    st.subheader("Add New Sale" if st.session_state.edit_index is None else "Edit Sale Entry")

    if st.session_state.edit_index is None:
        # Add mode
        with st.form("add_sale_form", clear_on_submit=True):
            product = st.text_input("Product Name", key="add_product")
            quantity = st.number_input("Quantity Sold", min_value=1, value=1, key="add_quantity")
            price = st.number_input("Price per Unit (₹)", min_value=0.01, value=1.00, format="%.2f", key="add_price")
            submitted = st.form_submit_button("Add Sale")
            if submitted:
                if add_sale(product, quantity, price):
                    st.success(f"Added sale: {product} ({quantity} @ ₹{price:.2f})")
                else:
                    st.error("Product name cannot be empty.")
    else:
        # Edit mode
        idx = st.session_state.edit_index
        current = st.session_state.sales_data[idx]
        product = st.text_input("Product Name", value=current["Product"], key="edit_product")
        quantity = st.number_input("Quantity Sold", min_value=1, value=current["Quantity"], key="edit_quantity")
        price = st.number_input("Price per Unit (₹)", min_value=0.01, value=current["Price"], format="%.2f", key="edit_price")
        update_col, cancel_col = st.columns(2)
        with update_col:
            if st.button("Update Entry"):
                update_sale(idx, product, quantity, price)
                st.success(f"Updated entry for '{product}'.")
                st.session_state.edit_index = None
        with cancel_col:
            if st.button("Cancel Edit"):
                st.session_state.edit_index = None

    # --- Display Sales Data ---
    st.subheader("Today's Sales Data")
    if len(st.session_state.sales_data) == 0:
        st.info("No sales entries yet. Please add a sale.")
    else:
        df = pd.DataFrame(st.session_state.sales_data)
        st.dataframe(df, use_container_width=True)

        # Select and operate on entries
        st.subheader("Manage Sales Entries")
        labels = [f"{e['Product']} — Qty: {e['Quantity']}, Price: ₹{e['Price']:.2f}" for e in st.session_state.sales_data]
        selected = st.selectbox("Select Entry to Edit or Delete", options=range(len(labels)), format_func=lambda i: labels[i])

        manage_col1, manage_col2 = st.columns(2)
        with manage_col1:
            if st.button("Edit Selected Entry"):
                st.session_state.edit_index = selected
        with manage_col2:
            if st.button("Delete Selected Entry"):
                delete_sale(selected)
                st.success("Deleted selected entry.")

    # --- Summary & Visualization ---
    if len(st.session_state.sales_data) > 0:
        st.subheader("Summary & Visualization")
        df = pd.DataFrame(st.session_state.sales_data)
        total_revenue = df["Revenue"].sum()
        st.metric("Total Revenue (₹)", f"{total_revenue:.2f}")

        st.write("### Revenue by Product")
        rev_by_product = df.groupby("Product")["Revenue"].sum().sort_values(ascending=False)
        st.bar_chart(rev_by_product)

        st.write("### Quantity and Revenue by Product")
        qty_rev_df = df.groupby("Product").agg(
            Total_Quantity=pd.NamedAgg(column="Quantity", aggfunc="sum"),
            Total_Revenue=pd.NamedAgg(column="Revenue", aggfunc="sum"),
        ).sort_values(by="Total_Revenue", ascending=False)
        st.dataframe(qty_rev_df.style.format({"Total_Revenue": "₹{:.2f}"}))

        # Additional stats
        top_product = rev_by_product.idxmax()
        top_revenue = rev_by_product.max()
        total_quantity = df["Quantity"].sum()
        avg_revenue = df["Revenue"].mean()

        stats_col1, stats_col2, stats_col3 = st.columns(3)
        stats_col1.info(f"Top Product: **{top_product}**\nRevenue: ₹{top_revenue:.2f}")
        stats_col2.info(f"Total Items Sold: **{total_quantity}**")
        stats_col3.info(f"Average Revenue per Sale: ₹{avg_revenue:.2f}")

        # CSV download
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Sales Data as CSV",
            data=csv,
            file_name=f"sales_data_{date.today()}.csv",
            mime="text/csv"
        )

    # Footer
    st.markdown(
        """
        <footer style='text-align:center; font-size:12px; margin-top:30px; color:gray;'>
        © 2025 Uddhav Agarwal. All rights reserved. | 
        Supermarket Sales Analyzer &mdash; Built with Streamlit for educational purposes.
        </footer>
        """, unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
