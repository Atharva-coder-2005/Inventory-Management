import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from decimal import Decimal


# ---------------------- STYLING & THEME ---------------------- #


def setup_style(root: tk.Tk) -> None:
    """Configure a modern, clean ttk theme for the whole app."""
    root.configure(bg="#0f172a")  # dark slate background

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    primary_color = "#0284c7"  # cyan-600
    primary_hover = "#0369a1"  # cyan-700
    bg_card = "#1e293b"        # slate-800
    fg_text = "#e5e7eb"        # gray-200

    style.configure(
        "TLabel",
        background=bg_card,
        foreground=fg_text,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Header.TLabel",
        background="#0f172a",
        foreground="#e5e7eb",
        font=("Segoe UI", 18, "bold"),
    )
    style.configure(
        "SubHeader.TLabel",
        background="#0f172a",
        foreground="#9ca3af",
        font=("Segoe UI", 10),
    )
    style.configure(
        "Card.TFrame",
        background=bg_card,
        borderwidth=1,
        relief="ridge",
    )
    style.configure(
        "TButton",
        font=("Segoe UI", 10, "bold"),
        padding=6,
    )
    style.map(
        "TButton",
        foreground=[("disabled", "#9ca3af"), ("!disabled", "#e5e7eb")],
        background=[("active", primary_hover), ("!active", primary_color)],
    )

    style.configure(
        "Accent.TButton",
        font=("Segoe UI", 10, "bold"),
        padding=8,
        background=primary_color,
        foreground="#e5e7eb",
    )


def center_window(root: tk.Tk, width: int = 900, height: int = 550) -> None:
    """Center the main window on the screen."""
    root.update_idletasks()
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    root.geometry(f"{width}x{height}+{x}+{y}")

# ---------------------- DATABASE CONNECTION ---------------------- #

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Atharva1998@",
        database="sample_shop",
    )
    curr = conn.cursor(buffered=True)
except Exception as e:
    raise SystemExit(f"Database connection failed: {e}")


# ---------------------- BILL GENERATION (PDF) ---------------------- #

def generate_bill_gui(
    customer_name,
    purchased_items,
    sub_total,
    shop_name,
    invoice_no,
    gst_rate=0.0,
    gst_amount=0.0,
    grand_total=None,
):
    """
    Generate PDF bill (same format as CLI version, used from GUI).
    """
    if grand_total is None:
        grand_total = sub_total + gst_amount

    filename = f"bill_{customer_name}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    curr.execute("select shopname,phone,address,tnc from data_storage")
    data = curr.fetchone()
    shop_name = data[0]
    phone = data[1]
    address = data[2]
    tnc = data[3]
    c.drawCentredString(width / 2, height - 40, f"{shop_name}")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, height - 60, f"{address}")
    c.drawCentredString(width / 2, height - 75, f"Phone: {phone}")
    c.line(40, height - 90, width - 40, height - 90)

    c.setFont("Helvetica", 11)
    c.drawString(40, height - 115, f"Customer Name: {customer_name}")
    c.drawRightString(
        width - 40,
        height - 140,
        f"Invoice No: {invoice_no}",
    )
    c.drawRightString(
        width - 40,
        height - 115,
        f"Date: {datetime.datetime.now().strftime('%d-%m-%Y %H:%M')}",
    )

    y = height - 150
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Medicine")
    c.drawRightString(300, y, "Qty")
    c.drawRightString(380, y, "Unit Price")
    c.drawRightString(480, y, "Total")
    c.line(40, y - 5, width - 40, y - 5)

    y = height - 180
    c.setFont("Helvetica", 12)

    for item in purchased_items:
        name, qty, price = item
        c.drawString(50, y, name)
        c.drawString(285, y, str(qty))
        c.drawString(330, y, str(price))
        c.drawString(455, y, str(qty * price))
        y -= 18

    c.line(300, y - 5, width - 40, y - 5)
    y -= 30
    c.setFont("Helvetica-Bold", 12)

    # Subtotal before GST
    c.drawRightString(380, y, "Sub Total:")
    c.drawRightString(500, y, f"Rs. {sub_total:.2f}")

    if gst_rate and gst_rate != 0:
        y -= 18
        c.setFont("Helvetica-Bold", 12)
        half_rate = gst_rate / 2.0
        half_amount = gst_amount / 2.0

        # CGST
        c.drawRightString(380, y, f"CGST ({half_rate:.2f}%):")
        c.drawRightString(500, y, f"Rs. {half_amount:.2f}")

        # SGST (next line)
        y -= 18
        c.drawRightString(380, y, f"SGST ({half_rate:.2f}%):")
        c.drawRightString(500, y, f"Rs. {half_amount:.2f}")

    # Grand total after GST
    y -= 18
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(380, y, "Grand Total:")
    c.drawRightString(500, y, f"Rs. {grand_total:.2f}")

    c.line(40, 170, width - 40, 170)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(40, 155, "Terms & Conditions:")

    text = c.beginText(40, 140)
    text.setFont("Helvetica", 8)
    for line in tnc.split("\n"):
        text.textLine(line)
    c.drawText(text)

    c.setFont("Helvetica", 9)
    c.drawRightString(width - 40, 60, "Authorised Signatory")

    c.save()
    messagebox.showinfo("Bill Generated", f"Bill saved as {filename}")


# ---------------------- GUI WINDOWS / ACTIONS ---------------------- #

def add_item_window():
    win = tk.Toplevel(root)
    win.title("Add / Update Inventory Item")
    win.configure(bg="#0f172a")

    container = ttk.Frame(win, style="Card.TFrame", padding=15)
    container.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
    win.grid_rowconfigure(0, weight=1)
    win.grid_columnconfigure(0, weight=1)

    ttk.Label(container, text="Add / Update Medicine", font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=2, pady=(0, 10), sticky="w"
    )

    ttk.Label(container, text="Medicine Name:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
    ttk.Label(container, text="Price (Rs.):").grid(row=2, column=0, padx=5, pady=5, sticky="e")
    ttk.Label(container, text="Quantity:").grid(row=3, column=0, padx=5, pady=5, sticky="e")

    name_var = tk.StringVar()
    price_var = tk.StringVar()
    qty_var = tk.StringVar()

    ttk.Entry(container, textvariable=name_var, width=30).grid(row=1, column=1, padx=5, pady=5, sticky="w")
    ttk.Entry(container, textvariable=price_var, width=15).grid(row=2, column=1, padx=5, pady=5, sticky="w")
    ttk.Entry(container, textvariable=qty_var, width=15).grid(row=3, column=1, padx=5, pady=5, sticky="w")

    def save_item():
        name = name_var.get().strip()
        try:
            price = float(price_var.get())
            qty = int(qty_var.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid price and quantity.")
            return

        if not name:
            messagebox.showerror("Error", "Medicine name is required.")
            return

        curr.execute("SELECT product_id FROM products WHERE product_name=%s", (name,))
        res = curr.fetchone()

        if not res:
            curr.execute("SELECT COALESCE(MAX(product_id),0)+1 FROM products")
            product_id = curr.fetchone()[0]
            curr.execute(
                "INSERT INTO products (product_id, product_name) VALUES (%s,%s)",
                (product_id, name)
            )
        else:
            product_id = res[0]

        total_cost = price * qty

        curr.execute("SELECT account FROM bankings")
        bank_balance = curr.fetchone()[0]

        if bank_balance < total_cost:
            messagebox.showerror(
                "Insufficient Funds",
                f"Not enough balance.\nRequired: ₹{total_cost}\nAvailable: ₹{bank_balance}"
            )
            return
        # 2. Margin logic (default 20%)
        margin = 20
        sell_price = round(price * (1 + margin/100), 2)

        # 3. Insert NEW batch
        curr.execute("""
            INSERT INTO inventory_batches
            (product_id, buy_price, sell_price, quantity, purchase_date, expiry_date, margin_percent)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (
            product_id,
            price,
            sell_price,
            qty,
            datetime.date.today(),
            datetime.date.today() + datetime.timedelta(days=365),
            margin
        ))
        curr.execute("""
            INSERT INTO transactions
            (product_name, qty, unit_price, total_price, type)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            name,
            qty,
            price,
            qty * price,
            "purchase",
        ))
        curr.execute(
            "UPDATE bankings SET account = account - %s",
            (total_cost,)
        )
        conn.commit()
        messagebox.showinfo("Success", "Item saved successfully.")
        win.destroy()

    ttk.Button(container, text="Save Item", style="Accent.TButton", command=save_item).grid(
        row=4, column=0, columnspan=2, pady=(15, 0)
    )


def delete_item_window():
    win = tk.Toplevel(root)
    win.title("Delete Medicine")
    win.configure(bg="#0f172a")

    container = ttk.Frame(win, style="Card.TFrame", padding=15)
    container.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
    win.grid_rowconfigure(0, weight=1)
    win.grid_columnconfigure(0, weight=1)

    ttk.Label(container, text="Delete Medicine", font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=2, pady=(0, 10), sticky="w"
    )

    ttk.Label(container, text="Medicine Name:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
    name_var = tk.StringVar()
    ttk.Entry(container, textvariable=name_var, width=30).grid(row=1, column=1, padx=5, pady=5, sticky="w")

    def delete_item():
        name = name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Medicine name is required.")
            return
        curr.execute("""
            DELETE FROM inventory_batches
            WHERE product_id = (SELECT product_id FROM products WHERE product_name=%s)
        """, (name,))

        curr.execute("DELETE FROM products WHERE product_name=%s", (name,))
        conn.commit()
        messagebox.showinfo("Success", f"{name} deleted from inventory (if it existed).")
        win.destroy()

    ttk.Button(container, text="Delete", style="Accent.TButton", command=delete_item).grid(
        row=2, column=0, columnspan=2, pady=(15, 0)
    )


def show_inventory_window():
    win = tk.Toplevel(root)
    win.title("Inventory")
    win.configure(bg="#0f172a")

    container = ttk.Frame(win, style="Card.TFrame", padding=10)
    container.pack(fill="both", expand=True, padx=20, pady=20)

    ttk.Label(container, text="Current Inventory", font=("Segoe UI", 12, "bold")).pack(
        anchor="w", pady=(0, 5)
    )

    tree = ttk.Treeview(container, columns=("id", "name","qty"), show="headings", height=15)
    tree.heading("id", text="ID")
    tree.heading("name", text="Medicine")
    tree.heading("qty", text="Quantity")
    tree.column("id", width=60, anchor="center")
    tree.column("name", width=200,anchor="center")
    tree.column("qty", width=80, anchor="center")
    tree.pack(fill="both", expand=True)

    curr.execute("""
    SELECT 
        p.product_id,
        p.product_name,
        COALESCE(SUM(b.quantity),0)
    FROM products p
    LEFT JOIN inventory_batches b ON p.product_id = b.product_id
    GROUP BY p.product_id, p.product_name
    """)

    for row in curr.fetchall():
        tree.insert("", "end", values=row)

def sell_items_window():
    win = tk.Toplevel(root)
    win.title("Sell Items / Billing")
    win.configure(bg="#0f172a")

    container = ttk.Frame(win, style="Card.TFrame", padding=10)
    container.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
    win.grid_rowconfigure(0, weight=1)
    win.grid_columnconfigure(0, weight=1)

    ttk.Label(container, text="New Invoice", font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=4, sticky="w", pady=(0, 10)
    )

    ttk.Label(container, text="Customer Name:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
    customer_var = tk.StringVar()
    ttk.Entry(container, textvariable=customer_var).grid(
        row=1, column=1, padx=5, pady=5, columnspan=3, sticky="we"
    )

    # Item entry controls
    ttk.Label(container, text="Medicine Name:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
    ttk.Label(container, text="Quantity:").grid(row=2, column=2, padx=5, pady=5, sticky="e")
    med_var = tk.StringVar()
    qty_var = tk.StringVar()
    ttk.Entry(container, textvariable=med_var).grid(row=2, column=1, padx=5, pady=5)
    ttk.Entry(container, textvariable=qty_var, width=8).grid(row=2, column=3, padx=5, pady=5)

    # GST controls
    ttk.Label(container, text="GST % (total):").grid(row=3, column=0, padx=5, pady=5, sticky="e")
    gst_var = tk.StringVar(value="0")
    ttk.Entry(container, textvariable=gst_var, width=8).grid(row=3, column=1, padx=5, pady=5, sticky="w")

    # Items list
    cols = ("name", "qty", "unit_price", "total")
    tree = ttk.Treeview(container, columns=cols, show="headings", height=8)
    for col in cols:
        tree.heading(col, text=col.capitalize())
    tree.column("name", width=180)
    tree.column("qty", width=60, anchor="e")
    tree.column("unit_price", width=80, anchor="e")
    tree.column("total", width=80, anchor="e")
    tree.grid(row=4, column=0, columnspan=4, padx=5, pady=5, sticky="nsew")

    container.grid_rowconfigure(4, weight=1)
    container.grid_columnconfigure(1, weight=1)

    items = []
    sub_total = 0.0

    def add_item_to_bill():
        nonlocal sub_total
        name = med_var.get().strip()
        try:
            qty = int(qty_var.get())
        except ValueError:
            messagebox.showerror("Error", "Quantity must be an integer.")
            return

        if not name or qty <= 0:
            messagebox.showerror("Error", "Enter a valid medicine name and quantity.")
            return

        # Get product ID
        curr.execute("SELECT product_id FROM products WHERE product_name=%s", (name,))
        res = curr.fetchone()
        if not res:
            messagebox.showerror("Error", "Medicine not found in products table.")
            return

        product_id = res[0]

        # Use same batch logic as CLI: FIFO by expiry/purchase
        curr.execute(
            """
            SELECT batch_id, quantity, sell_price
            FROM inventory_batches
            WHERE product_id=%s AND quantity > 0
            ORDER BY expiry_date ASC, purchase_date ASC
            """,
            (product_id,),
        )
        batches = curr.fetchall()
        if not batches:
            messagebox.showerror("Error", "No stock available for this medicine.")
            return

        remaining_qty = qty
        item_total =0.0

        for batch_id, batch_qty, sell_price in batches:
            if remaining_qty <= 0:
                break
            sell_from_batch = min(batch_qty, remaining_qty)

            curr.execute(
                """
                UPDATE inventory_batches
                SET quantity = quantity - %s
                WHERE batch_id = %s
                """,
                (sell_from_batch, batch_id),
            )

            curr.execute("""
                INSERT INTO transactions
                (product_name, qty, unit_price, total_price, type)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                name,
                sell_from_batch,
                sell_price,
                float(sell_from_batch) * float(sell_price),
                "sell",
            ))

            item_total += float(sell_from_batch) * float(sell_price)
            remaining_qty -= sell_from_batch

        if remaining_qty > 0:
            conn.rollback()
            messagebox.showerror("Error", f"Only {qty - remaining_qty} units available.")
            return

        # Update bank balance
        curr.execute("SELECT account FROM bankings")
        total_balance = curr.fetchone()[0]
        curr.execute(
            "UPDATE bankings SET account=%s",
            (float(total_balance) + item_total,),
        )
        conn.commit()

        unit_price = round(float(item_total / qty), 2)
        items.append((name, qty, unit_price))
        sub_total += item_total
        tree.insert("", "end", values=(name, qty, unit_price, item_total))

        med_var.set("")
        qty_var.set("")

    def finalize_bill():
        nonlocal sub_total
        customer_name = customer_var.get().strip()
        if not customer_name:
            messagebox.showerror("Error", "Customer name is required.")
            return
        if not items:
            messagebox.showerror("Error", "No items in bill.")
            return

        # Create invoice row
        curr.execute(
            "INSERT INTO invoices (customer_name, grand_total) VALUES (%s, %s)",
            (customer_name, 0),
        )
        conn.commit()
        invoice_no = curr.lastrowid

        # GST handling
        try:
            gst_rate = float(gst_var.get())
        except ValueError:
            gst_rate = 0.0

        gst_amount = 0.0
        cgst_amount = 0.0
        sgst_amount = 0.0
        grand_total_with_gst = sub_total

        if gst_rate > 0:
            gst_amount = round(sub_total * gst_rate / 100, 2)
            cgst_amount = round(gst_amount / 2.0, 2)
            sgst_amount = round(gst_amount - cgst_amount, 2)
            grand_total_with_gst = round(sub_total + gst_amount, 2)

        # Update invoice with totals and GST breakdown
        curr.execute(
            """
            UPDATE invoices
            SET sub_total=%s,
                gst_rate=%s,
                cgst_amount=%s,
                sgst_amount=%s,
                grand_total=%s
            WHERE invoice_no=%s
            """,
            (sub_total, gst_rate, cgst_amount, sgst_amount, grand_total_with_gst, invoice_no),
        )
        conn.commit()

        curr.execute("SELECT shopname FROM data_storage LIMIT 1")
        shop_name = curr.fetchone()[0]

        generate_bill_gui(
            customer_name,
            items,
            sub_total,
            shop_name,
            invoice_no,
            gst_rate,
            gst_amount,
            grand_total_with_gst,
        )

        messagebox.showinfo("Success", "Sale completed and invoice generated.")
        win.destroy()

    ttk.Button(container, text="Add Item", command=add_item_to_bill).grid(row=2, column=4, padx=5, pady=5)
    ttk.Button(container, text="Finalize Bill", style="Accent.TButton", command=finalize_bill).grid(
        row=3, column=3, padx=5, pady=5, sticky="e"
    )


def profit_loss_window():
    win = tk.Toplevel(root)
    win.title("Monthly Profit / Loss")
    win.configure(bg="#0f172a")

    container = ttk.Frame(win, style="Card.TFrame", padding=15)
    container.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
    win.grid_rowconfigure(0, weight=1)
    win.grid_columnconfigure(0, weight=1)

    ttk.Label(container, text="Monthly Profit / Loss", font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=2, pady=(0, 10), sticky="w"
    )

    ttk.Label(container, text="Month (e.g. january):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
    ttk.Label(container, text="Year (e.g. 2025):").grid(row=2, column=0, padx=5, pady=5, sticky="e")

    month_var = tk.StringVar()
    year_var = tk.StringVar()

    ttk.Entry(container, textvariable=month_var).grid(row=1, column=1, padx=5, pady=5)
    ttk.Entry(container, textvariable=year_var).grid(row=2, column=1, padx=5, pady=5)

    def calculate():
        month = month_var.get().strip().lower()
        try:
            year = int(year_var.get())
        except ValueError:
            messagebox.showerror("Error", "Enter a valid year.")
            return

        d = {
            "january": "01",
            "february": "02",
            "march": "03",
            "april": "04",
            "may": "05",
            "june": "06",
            "july": "07",
            "august": "08",
            "september": "09",
            "october": "10",
            "november": "11",
            "december": "12",
        }
        if month not in d:
            messagebox.showerror("Error", "Enter a valid month name.")
            return

        start = f"{year}-{d[month]}-01 00:00:00"
        curr.execute("""
            SELECT 
                COALESCE(SUM((t.unit_price - b.buy_price) * t.qty), 0)
            FROM transactions t
            JOIN inventory_batches b
            ON t.unit_price = b.sell_price
            WHERE t.type = 'sell'
            AND t.date BETWEEN %s AND LAST_DAY(%s)
        """, (start, start))

        profit = curr.fetchone()[0]

        if profit > 0:
            messagebox.showinfo(
                "Profit",
                f"You made a PROFIT of ₹{profit:.2f} in {month.capitalize()}, {year}"
            )
        elif profit < 0:
            messagebox.showinfo(
                "Loss",
                f"You incurred a LOSS of ₹{abs(profit):.2f} in {month.capitalize()}, {year}"
            )
        else:
            messagebox.showinfo(
                "Result",
                f"No Profit / No Loss in {month.capitalize()}, {year}"
            )
    ttk.Button(container, text="Calculate", style="Accent.TButton", command=calculate).grid(
        row=3, column=0, columnspan=2, pady=15
    )


def monthly_report_window():
    win = tk.Toplevel(root)
    win.title("Monthly Report")
    win.configure(bg="#0f172a")

    container = ttk.Frame(win, style="Card.TFrame", padding=15)
    container.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
    win.grid_rowconfigure(0, weight=1)
    win.grid_columnconfigure(0, weight=1)

    ttk.Label(container, text="Monthly Report", font=("Segoe UI", 12, "bold")).grid(
        row=0, column=0, columnspan=2, pady=(0, 10), sticky="w"
    )

    ttk.Label(container, text="Type:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
    ttk.Label(container, text="Month (e.g. january):").grid(row=2, column=0, padx=5, pady=5, sticky="e")
    ttk.Label(container, text="Year (e.g. 2025):").grid(row=3, column=0, padx=5, pady=5, sticky="e")

    type_var = tk.StringVar(value="Sell")
    month_var = tk.StringVar()
    year_var = tk.StringVar()

    ttk.Combobox(container, textvariable=type_var, values=["Sell", "Purchase"], state="readonly").grid(
        row=1, column=1, padx=5, pady=5
    )
    ttk.Entry(container, textvariable=month_var).grid(row=2, column=1, padx=5, pady=5)
    ttk.Entry(container, textvariable=year_var).grid(row=3, column=1, padx=5, pady=5)

    def show_report():
        ttype = type_var.get()
        month = month_var.get().strip().lower()
        try:
            year = int(year_var.get())
        except ValueError:
            messagebox.showerror("Error", "Enter a valid year.")
            return

        d = {
            "january": "01",
            "february": "02",
            "march": "03",
            "april": "04",
            "may": "05",
            "june": "06",
            "july": "07",
            "august": "08",
            "september": "09",
            "october": "10",
            "november": "11",
            "december": "12",
        }
        if month not in d:
            messagebox.showerror("Error", "Enter a valid month name.")
            return

        start = f"{year}-{d[month]}-01 00:00:00"
        t_value = "sell" if ttype == "Sell" else "purchase"
        curr.execute(
            "SELECT SUM(total_price) FROM transactions WHERE type=%s AND date BETWEEN %s AND LAST_DAY(%s)",
            (t_value, start, start),
        )
        data = curr.fetchone()[0] or 0

        if ttype == "Sell":
            msg = f"Amount you received in {month.capitalize()}, {year} is {data}"
        else:
            msg = f"Amount you spent in {month.capitalize()}, {year} is {data}"

        messagebox.showinfo("Monthly Report", msg)

    ttk.Button(container, text="Show Report", style="Accent.TButton", command=show_report).grid(
        row=4, column=0, columnspan=2, pady=15
    )


# ---------------------- MAIN WINDOW ---------------------- #

root = tk.Tk()
root.title("Medical Inventory Management System")
setup_style(root)
center_window(root)
root.minsize(800, 500)

header_frame = ttk.Frame(root, padding=(20, 15))
header_frame.pack(fill="x")

title_lbl = ttk.Label(header_frame, text="Medical Inventory Management", style="Header.TLabel")
title_lbl.pack(anchor="w")
subtitle_lbl = ttk.Label(
    header_frame,
    text="Billing with GST (CGST + SGST), inventory, and monthly reporting",
    style="SubHeader.TLabel",
)
subtitle_lbl.pack(anchor="w", pady=(2, 0))

content_frame = ttk.Frame(root, style="Card.TFrame", padding=20)
content_frame.pack(fill="both", expand=True, padx=20, pady=15)

btn_frame = ttk.Frame(content_frame)
btn_frame.pack(expand=True)

ttk.Button(btn_frame, text="Add / Update Items", width=24, command=add_item_window).grid(
    row=0, column=0, padx=15, pady=10
)
ttk.Button(btn_frame, text="Sell / Billing (with GST)", width=24, command=sell_items_window).grid(
    row=0, column=1, padx=15, pady=10
)
ttk.Button(btn_frame, text="Delete Medicine", width=24, command=delete_item_window).grid(
    row=1, column=0, padx=15, pady=10
)
ttk.Button(btn_frame, text="Show Inventory", width=24, command=show_inventory_window).grid(
    row=1, column=1, padx=15, pady=10
)
ttk.Button(btn_frame, text="Monthly Profit / Loss", width=24, command=profit_loss_window).grid(
    row=2, column=0, padx=15, pady=10
)
ttk.Button(btn_frame, text="Monthly Report", width=24, command=monthly_report_window).grid(
    row=2, column=1, padx=15, pady=10
)
ttk.Button(btn_frame, text="Exit", width=24, command=root.destroy).grid(
    row=3, column=0, columnspan=2, pady=(20, 0)
)

status_bar = ttk.Label(root, text="Connected to database: sample_shop", anchor="w", style="SubHeader.TLabel")
status_bar.pack(fill="x", padx=10, pady=(0, 8))
root.mainloop()


