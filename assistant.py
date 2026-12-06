
import sqlite3


# DATABASE CONNECTION
def get_connection():
    return sqlite3.connect("premanand.db")


# TOTAL SALES
def get_sales():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0), COUNT(*)
        FROM sales
    """)

    revenue, bills = cursor.fetchone()

    conn.close()

    return revenue, bills


# TOTAL EXPENSES
def get_expenses():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
    """)

    expenses = cursor.fetchone()[0]

    conn.close()

    return expenses


# TOTAL PROFIT / SAVINGS DIFFERENCE
def get_profit():

    revenue, bills = get_sales()
    expenses = get_expenses()

    profit = revenue - expenses

    return revenue, expenses, profit


# CURRENT STOCK
def get_stock():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, stock_kg
        FROM products
        ORDER BY stock_kg ASC
    """)

    products = cursor.fetchall()

    conn.close()

    return products


# BUSINESS ASSISTANT
def ask_assistant(question):

    q = question.lower().strip()

    # HINDI LANGUAGE DETECTION
    hindi_words = [
        "कितना", "कितनी", "कितने", "आज",
        "बिक्री", "खर्च", "स्टॉक", "माल",
        "पेड़ा", "पेढा", "बताओ", "है", "कम",
        "मुनाफा", "नफा", "लाभ", "बचत"
    ]

    hindi_mode = any(word in q for word in hindi_words)

    # KEYWORDS
    profit_words = [
        "profit", "earning", "income",
        "munafa", "मुनाफा", "नफा",
        "लाभ", "बचत"
    ]

    sales_words = [
        "sale", "sales", "bikri",
        "बिक्री", "बेचा", "बेच", "कमाई"
    ]

    expense_words = [
        "expense", "expenses",
        "kharcha", "खर्च", "व्यय"
    ]

    stock_words = [
        "stock", "maal", "स्टॉक",
        "माल", "उपलब्ध", "बचा"
    ]

    low_stock_words = [
        "low stock", "कम स्टॉक",
        "कम माल", "khatam",
        "खत्म", "out of stock",
        "zero stock"
    ]

    # PROFIT ANALYSIS
    if any(word in q for word in profit_words):

        revenue, expenses, profit = get_profit()

        if hindi_mode:
            return (
                f"कुल बिक्री: ₹{revenue:.2f}\n"
                f"कुल खर्च: ₹{expenses:.2f}\n"
                f"कुल बचत: ₹{profit:.2f}"
            )

        return (
            f"Total Sales: Rs. {revenue:.2f}\n"
            f"Total Expenses: Rs. {expenses:.2f}\n"
            f"Profit: Rs. {profit:.2f}"
        )

    # SALES
    elif any(word in q for word in sales_words):

        revenue, bills = get_sales()

        if hindi_mode:
            return (
                f"कुल बिक्री: ₹{revenue:.2f}\n"
                f"कुल बिल: {bills}"
            )

        return (
            f"Total Sales: Rs. {revenue:.2f}\n"
            f"Total Bills: {bills}"
        )

    # EXPENSES
    elif any(word in q for word in expense_words):

        expenses = get_expenses()

        if hindi_mode:
            return f"कुल खर्च: ₹{expenses:.2f}"

        return f"Total Expenses: Rs. {expenses:.2f}"

    # LOW STOCK ALERT
    elif any(word in q for word in low_stock_words):

        products = get_stock()

        low_products = [
            (name, quantity)
            for name, quantity in products
            if quantity <= 5
        ]

        if not low_products:
            return "सभी प्रोडक्ट का स्टॉक पर्याप्त है।"

        result = "स्टॉक रिपोर्ट:\n"

        for name, quantity in low_products:

            if quantity == 0:
                result += (
                    f"🔴 {name}: स्टॉक पूरी तरह खत्म "
                    f"({quantity:.2f} KG)\n"
                )

            else:
                result += (
                    f"⚠️ {name}: स्टॉक कम है "
                    f"({quantity:.2f} KG)\n"
                )

        return result

    # ALL STOCK
    elif any(word in q for word in stock_words):

        products = get_stock()

        if hindi_mode:
            result = "वर्तमान स्टॉक:\n"
        else:
            result = "Current Stock:\n"

        for name, quantity in products:
            result += f"{name}: {quantity:.2f} KG\n"

        return result

    # UNKNOWN QUESTION
    else:

        return (
            "Sorry, I could not understand. "
            "Ask about sales, expenses, profit or stock."
        )
