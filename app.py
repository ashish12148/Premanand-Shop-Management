import streamlit as st
import sqlite3
from datetime import datetime

from database import (
    create_tables,
    add_default_products,
    get_products,
    create_sale
)

from assistant import ask_assistant


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Premanand Shop Management",
    page_icon="🏪",
    layout="wide"
)


# DATABASE SETUP
create_tables()
add_default_products()


# CREATE EXPENSE TABLE
def create_expense_table():
    conn = sqlite3.connect("premanand.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT,
            expense_date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_expense_table()


# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background-color: #FFFDF9;
}

.main-title {
    color: #E87516;
    font-size: 34px;
    font-weight: bold;
}

.subtitle {
    color: #9B6B28;
    font-size: 16px;
}

section[data-testid="stSidebar"] {
    background-color: #FFF3E6;
}

div[data-testid="stMetric"] {
    background-color: #FFF3E6;
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# HEADER
st.markdown(
    '<div class="main-title">PREMANAND NAMKIN AND SWEET</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">BAAVAJI KA CHIWADA FAMOUS</div>',
    unsafe_allow_html=True
)

st.divider()


# SIDEBAR MENU
menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Billing",
        "Products",
        "Inventory",
        "Sales Reports",
        "Expenses",
        "AI Assistant"
    ]
)


# SESSION STATE
if "cart" not in st.session_state:
    st.session_state.cart = []

if "last_bill" not in st.session_state:
    st.session_state.last_bill = None


# DATABASE HELPER
def get_connection():
    return sqlite3.connect("premanand.db")


# ==================================================
# DASHBOARD
# ==================================================

if menu == "Dashboard":

    st.header("📊 Dashboard")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM sales")
    total_bills = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COALESCE(SUM(total_amount), 0) FROM sales"
    )
    total_sales = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COALESCE(SUM(stock_kg), 0) FROM products"
    )
    total_stock = cursor.fetchone()[0]

    conn.close()

    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)

    col1.metric("Total Products", total_products)
    col2.metric("Total Bills", total_bills)
    col3.metric("Total Sales", f"₹{total_sales:.2f}")
    col4.metric("Available Stock", f"{total_stock:.2f} KG")

    st.info(
        "Sales and stock figures are calculated from your database. "
        "Profit is not calculated yet because product purchase costs "
        "are not recorded."
    )


# ==================================================
# BILLING
# ==================================================

elif menu == "Billing":

    st.header("🧾 Billing System")

    st.subheader("Create Customer Bill")

    customer_name = st.text_input("Customer Name")

    products = get_products()

    if products:

        product_names = [p[1] for p in products]

        selected_product = st.selectbox(
            "Select Product",
            product_names
        )

        product_details = next(
            p for p in products
            if p[1] == selected_product
        )

        product_id, name, price, stock = product_details

        col1, col2 = st.columns(2)

        col1.metric("Price per KG", f"₹{price:.2f}")
        col2.metric("Available Stock", f"{stock:.2f} KG")

        quantity = st.number_input(
            "Enter Quantity (KG)",
            min_value=0.0,
            value=0.0,
            step=0.05,
            format="%.2f"
        )

        total = price * quantity

        st.metric("Product Amount", f"₹{total:.2f}")

        if st.button("➕ Add to Cart"):

            if quantity <= 0:
                st.warning("Please enter a valid quantity.")

            else:

                already_added = sum(
                    item["quantity"]
                    for item in st.session_state.cart
                    if item["product_id"] == product_id
                )

                if already_added + quantity > stock:
                    st.error("Not enough stock available.")

                else:
                    st.session_state.cart.append({
                        "product_id": product_id,
                        "name": name,
                        "price": price,
                        "quantity": quantity,
                        "amount": total
                    })

                    st.success(
                        f"{name} added to cart successfully!"
                    )

    else:
        st.warning("No products available.")

    # CART
    st.divider()
    st.subheader("🛒 Shopping Cart")

    if st.session_state.cart:

        cart_total = 0

        for index, item in enumerate(st.session_state.cart):

            col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

            col1.write(item["name"])
            col2.write(f'{item["quantity"]:.2f} KG')
            col3.write(f'₹{item["amount"]:.2f}')

            if col4.button("❌", key=f"remove_{index}"):
                st.session_state.cart.pop(index)
                st.rerun()

            cart_total += item["amount"]

        st.divider()

        st.metric("Grand Total", f"₹{cart_total:.2f}")

        if st.button("✅ Complete Sale"):

            if not customer_name.strip():
                st.warning("Please enter customer name.")

            elif not st.session_state.cart:
                st.warning("Your cart is empty.")

            else:

                sale_items = [
                    (item["product_id"], item["quantity"])
                    for item in st.session_state.cart
                ]

                success, result, amount = create_sale(
                    customer_name.strip(),
                    sale_items
                )

                if success:

                    st.session_state.last_bill = {
                        "sale_id": result,
                        "customer": customer_name.strip(),
                        "amount": amount
                    }

                    st.session_state.cart = []

                    st.success(
                        f"Bill #{result} saved successfully!"
                    )

                else:
                    st.error(f"Sale failed: {result}")

    else:
        st.info("Your cart is empty. Add products to create a bill.")

    # LAST BILL
    if st.session_state.last_bill:

        st.divider()
        st.subheader("✅ Last Saved Bill")

        bill = st.session_state.last_bill

        st.write(f'Bill Number: {bill["sale_id"]}')
        st.write(f'Customer: {bill["customer"]}')
        st.write(f'Amount: ₹{bill["amount"]:.2f}')


# ==================================================
# PRODUCTS
# ==================================================

elif menu == "Products":

    st.header("📦 Product Management")

    products = get_products()

    st.subheader("Available Products")

    for product in products:

        product_id, name, price, stock = product

        with st.container(border=True):

            col1, col2, col3 = st.columns(3)

            col1.write(f"**{name}**")
            col2.write(f"₹{price:.2f} / KG")
            col3.write(f"{stock:.2f} KG Stock")

    st.divider()

    st.subheader("➕ Add New Product")

    new_name = st.text_input("Product Name")
    new_price = st.number_input(
        "Price per KG",
        min_value=0.0,
        step=10.0
    )

    if st.button("Save Product"):

        if not new_name.strip():
            st.warning("Enter product name.")

        elif new_price <= 0:
            st.warning("Enter a valid price.")

        else:

            conn = get_connection()
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    INSERT INTO products (name, price_per_kg)
                    VALUES (?, ?)
                """, (new_name.strip(), new_price))

                conn.commit()
                st.success("Product added successfully!")

            except sqlite3.IntegrityError:
                st.error("This product already exists.")

            finally:
                conn.close()


# ==================================================
# INVENTORY
# ==================================================

elif menu == "Inventory":

    st.header("📦 Inventory Management")

    st.subheader("➕ Add New Stock")

    products = get_products()

    if products:

        product_names = [p[1] for p in products]

        selected_product = st.selectbox(
            "Select Product",
            product_names,
            key="inventory_product"
        )

        quantity = st.number_input(
            "Enter Quantity (KG)",
            min_value=0.0,
            step=0.5,
            key="inventory_quantity"
        )

        if st.button("Add Stock"):

            if quantity <= 0:
                st.warning("Enter a valid quantity.")

            else:

                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE products
                    SET stock_kg = stock_kg + ?
                    WHERE name = ?
                """, (quantity, selected_product))

                conn.commit()
                conn.close()

                st.success(
                    f"{quantity:.2f} KG stock added to {selected_product}!"
                )

    st.divider()

    st.subheader("📋 Current Stock")

    products = get_products()

    for product in products:

        product_id, name, price, stock = product

        st.write(
            f"**{name}** — ₹{price:.2f} / KG — "
            f"{stock:.2f} KG"
        )


# ==================================================
# SALES REPORTS
# ==================================================

elif menu == "Sales Reports":

    st.header("📈 Sales Reports")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*), COALESCE(SUM(total_amount), 0)
        FROM sales
    """)

    total_bills, total_sales = cursor.fetchone()

    col1, col2 = st.columns(2)

    col1.metric("Total Bills", total_bills)
    col2.metric("Total Revenue", f"₹{total_sales:.2f}")

    st.divider()

    st.subheader("Recent Sales")

    cursor.execute("""
        SELECT id, customer_name, total_amount, sale_date
        FROM sales
        ORDER BY id DESC
    """)

    sales = cursor.fetchall()

    conn.close()

    if sales:

        for sale in sales:

            bill_id, customer, amount, sale_date = sale

            with st.container(border=True):

                st.write(f"**Bill #{bill_id}**")
                st.write(f"Customer: {customer}")
                st.write(f"Amount: ₹{amount:.2f}")
                st.caption(sale_date)

    else:
        st.info("No sales records available yet.")


# ==================================================
# EXPENSES
# ==================================================

elif menu == "Expenses":

    st.header("💰 Expense Management")

    st.subheader("➕ Add New Expense")

    category = st.selectbox(
        "Expense Category",
        [
            "Raw Material",
            "Rent",
            "Electricity",
            "Transport",
            "Salary",
            "Packaging",
            "Other"
        ]
    )

    amount = st.number_input(
        "Expense Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    note = st.text_input("Expense Description")

    if st.button("Save Expense"):

        if amount <= 0:
            st.warning("Enter a valid expense amount.")

        else:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO expenses
                (category, amount, note, expense_date)
                VALUES (?, ?, ?, ?)
            """, (
                category,
                amount,
                note,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            conn.commit()
            conn.close()

            st.success("Expense saved successfully!")

    st.divider()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
    """)

    total_expenses = cursor.fetchone()[0]

    st.metric("Total Recorded Expenses", f"₹{total_expenses:.2f}")

    cursor.execute("""
        SELECT category, amount, note, expense_date
        FROM expenses
        ORDER BY id DESC
    """)

    expenses = cursor.fetchall()

    conn.close()

    st.subheader("Expense History")

    if expenses:

        for expense in expenses:

            category, amount, note, expense_date = expense

            with st.container(border=True):

                st.write(f"**{category}** — ₹{amount:.2f}")
                st.write(note)
                st.caption(expense_date)

    else:
        st.info("No expenses recorded yet.")


# ==================================================
# FREE BUSINESS ASSISTANT
# ==================================================

elif menu == "AI Assistant":

    st.header("🤖 Free Business Assistant")

    st.caption(
        "Ask questions about your shop's actual database records."
    )

    st.info(
        "This is a free rule-based assistant. "
        "It does not use OpenAI API or require paid AI services."
    )

    question = st.text_input(
        "Ask your business question",
        placeholder="Example: show sales, show expenses, show stock"
    )

    if st.button("Ask Assistant"):

        if question.strip():

            answer = ask_assistant(question)

            st.success("Assistant Response")

            st.text(answer)

        else:

            st.warning("Please enter your question.")