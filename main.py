import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import os
from database import *
import platform
from tkinter import ttk, messagebox
from database import get_customer_history

# Load Background Image
from PIL import Image, ImageTk

def set_background(window, image_path):
    # Load the image
    bg_image = Image.open(image_path)
    
    # Get window size
    window_width = window.winfo_screenwidth()
    window_height = window.winfo_screenheight()
    
    # Resize image to fit the screen
    bg_image = bg_image.resize((window_width, window_height), Image.Resampling.LANCZOS)
    
    # Convert to PhotoImage
    bg_photo = ImageTk.PhotoImage(bg_image)
    
    # Create label with background image
    bg_label = tk.Label(window, image=bg_photo)
    bg_label.image = bg_photo  # Keep reference to prevent garbage collection
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)  # Cover full window


# Initialize the database
initialize_db()

# Global Data Structures
order_vars = {}

def login():
    username = user_entry.get()
    password = pass_entry.get()

    if get_user(username, password):
        login_window.destroy()
        main_window()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password!")

def refresh_menu():
    global order_vars
    menu_list.delete(0, tk.END)
    
    menu_items = get_menu()
    order_vars = {}

    for item, price in menu_items:
        menu_list.insert(tk.END, f"{item}: Rs {price}")
        order_vars[item] = tk.StringVar(value="0")

    update_order_fields()

def add_item():
    item = new_item_entry.get().strip()
    price = new_price_entry.get().strip()

    if item and price.isdigit():
        add_menu_item(item, int(price))
        refresh_menu()
        new_item_entry.delete(0, tk.END)
        new_price_entry.delete(0, tk.END)
    else:
        messagebox.showerror("Error", "Enter valid item name and p")

def remove_item():
    item = remove_item_entry.get().strip()
    if item:
        remove_menu_item(item)
        refresh_menu()
    else:
        messagebox.showerror("Error", "Item not found in menu!")

def update_order_fields():
    for widget in order_frame.winfo_children():
        widget.destroy()
    
    tk.Label(order_frame, text="Order Items", font=("Arial", 14), bg="#F0F0F0").grid(row=0, column=0, columnspan=2)
    
    tk.Label(order_frame, text="Customer Name:").grid(row=1, column=0, padx=10, pady=5)
    tk.Entry(order_frame, textvariable=customer_name_var).grid(row=1, column=1, padx=10, pady=5)
    
    tk.Label(order_frame, text="Table Number:").grid(row=2, column=0, padx=10, pady=5)
    tk.Entry(order_frame, textvariable=table_number_var).grid(row=2, column=1, padx=10, pady=5)
    
    row = 3
    for item in order_vars:
        tk.Label(order_frame, text=item, bg="#E8E8E8").grid(row=row, column=0, padx=10, pady=5)
        tk.Entry(order_frame, textvariable=order_vars[item]).grid(row=row, column=1, padx=10, pady=5)
        row += 1
    
    tk.Button(order_frame, text="Place Order", command=place_order, bg="#A2C3A4").grid(row=row, column=0, pady=10)
    tk.Button(order_frame, text="Reset Order", command=reset_order, bg="#D98880").grid(row=row, column=1, pady=10)

def place_order():
    customer_name = customer_name_var.get().strip()
    table_number = table_number_var.get().strip()
    
    if not customer_name or not table_number:
        messagebox.showerror("Error", "Please enter customer name and table number!")
        return
    
    total = 0
    order_details = []

    for item, var in order_vars.items():
        qty = int(var.get())
        if qty > 0:
            total += qty * [price for menu_item, price in get_menu() if menu_item == item][0]
            order_details.append(f"{item} x {qty}")

    if total == 0:
        messagebox.showerror("Error", "No items ordered!")
        return

    save_order(customer_name, table_number, ", ".join(order_details), total)
    messagebox.showinfo("Order Placed", f"Order confirmed for {customer_name} at Table {table_number}.\nTotal: Rs {total}")
    generate_invoice(customer_name, table_number, "\n".join(order_details), total)
    reset_order()

def reset_order():
    customer_name_var.set("")
    table_number_var.set("")
    for var in order_vars.values():
        var.set("0")

def main_window():
    global menu_list, order_frame, customer_name_var, table_number_var
    global new_item_entry, new_price_entry, remove_item_entry  # Declare them as global

    root = tk.Tk()
    root.title("Cafe Management System")
    root.geometry("700x500")
    root.configure(bg="#F8F9FA")

    # Apply full-screen background
    set_background(root, "background_img.jpg")  # Replace with your image file



    customer_name_var = tk.StringVar()
    table_number_var = tk.StringVar()
    
    tk.Label(root, text="Cafe Management System", font=("Arial", 18), bg="#5D6D7E", fg="white", pady=10).pack(fill=tk.X)
    
    menu_frame = tk.Frame(root, bg="#D6DBDF", padx=10, pady=10)
    menu_frame.pack(side=tk.LEFT, padx=20, pady=20, fill=tk.Y)
    
    tk.Label(menu_frame, text="Menu", font=("Arial", 14), bg="#ABB2B9", fg="black").pack()
    menu_list = tk.Listbox(menu_frame, height=25, width=30, bg="#F0F0F0",font=("Arial", 11))
    menu_list.pack()
    
    # **Define the new item entry field before using it**
    tk.Label(menu_frame, text="Add New Item",font=("Arial", 10)).pack()
    new_item_entry = tk.Entry(menu_frame)
    new_item_entry.pack()
    new_price_entry = tk.Entry(menu_frame)
    new_price_entry.pack()
    tk.Button(menu_frame, text="Add to Menu", command=add_item, bg="#85C1E9").pack()
    
    # **Define the remove item entry field before using it**
    tk.Label(menu_frame, text="Remove Item",font=("Arial", 10)).pack()
    remove_item_entry = tk.Entry(menu_frame)
    remove_item_entry.pack()
    tk.Button(menu_frame, text="Remove from Menu", command=remove_item, bg="#EC7063").pack()
    
    order_frame = tk.Frame(root, bg="#F0F0F0", padx=20, pady=20)
    order_frame.pack(side=tk.RIGHT, padx=20, pady=20, fill=tk.BOTH, expand=True)
    
    refresh_menu()

    #-------------------------------- History Data ------------------------------#
    # Create a frame for customer history section
    history_frame = tk.Frame(root, bg="#F8F9FA", pady=10)
    history_frame.pack()

    # Label and Entry for Customer Name
    tk.Label(history_frame, text="Enter Customer Name:", bg="#F8F9FA").pack(side=tk.LEFT, padx=5)
    history_entry = tk.Entry(history_frame)
    history_entry.pack(side=tk.LEFT, padx=5)

    # Button to View History
    tk.Button(history_frame, text="View Customer History", command=lambda: show_customer_history(history_entry.get()), bg="#F39C12").pack(side=tk.LEFT)
    #--------------------------------------------------------------------------------------------#

    # tk.Button(root, text="View Customer History", command=show_customer_history, bg="#F39C12").pack(pady=5)
    tk.Button(root, text="Logout", command=root.destroy, bg="#B03A2E", fg="white").pack(pady=10)
    
    root.mainloop()


def generate_invoice(customer_name, table_number, order_details, total):
    invoice_window = tk.Toplevel()
    invoice_window.title("Invoice Bill")
    invoice_window.geometry("400x400")
    invoice_window.configure(bg="white")

    formatted_order_details = "\n".join([f"    {item}" for item in order_details.split("\n")])

    invoice_text = f"""
    Café Management System
    -------------------------------
    Customer: {customer_name}
    Table No: {table_number}
    -------------------------------
    Order Details:
{formatted_order_details}
    -------------------------------
    Total Amount: Rs {total}
    -------------------------------
    Thank you! Visit Again.
    """

    invoice_label = tk.Label(invoice_window, text=invoice_text, font=("Courier", 12), justify="left", bg="white")
    invoice_label.pack(padx=10, pady=10)

    # Save the invoice as a text file
    def save_invoice():
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if file_path:
            with open(file_path, "w") as file:
                file.write(invoice_text)
            messagebox.showinfo("Saved", "Invoice saved successfully!")
    
    # **Print the invoice**
    # def print_invoice():
    #     file_path = "bill.txt"
    #     with open(file_path, "w") as file:
    #         file.write(invoice_text)

    #     # Detect OS and send to printer
    #     if platform.system() == "Windows":
    #         os.startfile(file_path, "print")  # Windows Print Command
    #     elif platform.system() == "Linux" or platform.system() == "Darwin":  # macOS/Linux
    #         os.system(f"lp {file_path}")  # Sends file to default printer

    #     messagebox.showinfo("Printing", "Bill is being printed...")

    tk.Button(invoice_window, text="Save Invoice", command=save_invoice, bg="green", fg="white").pack(pady=10)
    # tk.Button(invoice_window, text="Print Bill", command=print_invoice, bg="blue", fg="white").pack(pady=5)
    tk.Button(invoice_window, text="Close", command=invoice_window.destroy, bg="red", fg="white").pack(pady=5)

def show_customer_history(customer_name):
    customer_name = customer_name.strip()

    if not customer_name:
        messagebox.showerror("Error", "Please enter a customer name!")
        return

    history = get_customer_history(customer_name)

    if not history:
        messagebox.showinfo("No History", f"No previous orders found for {customer_name}.")
        return

    history_window = tk.Toplevel()
    history_window.title(f"Order History - {customer_name}")
    history_window.geometry("500x300")

    columns = ("Date", "Table No", "Order Details", "Total")
    tree = ttk.Treeview(history_window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    for order in history:
        tree.insert("", "end", values=order)

    tree.pack(expand=True, fill="both")

    tk.Button(history_window, text="Close", command=history_window.destroy).pack(pady=5)



login_window = tk.Tk()
login_window.title("Login")
login_window.geometry("300x200")

set_background(login_window, "login_bg.jpg")  # Change to your login background image

# Define entry fields globally before they are accessed in the login function
frame = tk.Frame(login_window, bg="white", padx=20, pady=20)
frame.place(relx=0.5, rely=0.5, anchor="center")  # Center the frame

tk.Label(frame, text="Username:", font=("Arial", 14)).pack(pady=5)
user_entry = tk.Entry(frame, font=("Arial", 14))
user_entry.pack(pady=5)

tk.Label(frame, text="Password:", font=("Arial", 14)).pack(pady=5)
pass_entry = tk.Entry(frame, show="*", font=("Arial", 14))
pass_entry.pack(pady=5)

tk.Button(frame, text="Login", command=login, font=("Arial", 12), bg="green", fg="white").pack(pady=10)


login_window.mainloop()