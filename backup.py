import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk  # Import PIL for handling image formats
import os

# Load Background Image
def set_background(window, image_path):
    bg_image = Image.open(image_path)
    bg_image = bg_image.resize((700, 500), Image.Resampling.LANCZOS)  # Resize to match window size
    bg_photo = ImageTk.PhotoImage(bg_image)

    bg_label = tk.Label(window, image=bg_photo)
    bg_label.image = bg_photo  # Keep reference
    bg_label.place(relwidth=1, relheight=1)  # Stretch background to full window


# Sample User Credentials for Login
USER_CREDENTIALS = {"admin": "password123"}

# Global Data Structures
menu = {
    "Tea": 5, "Idly": 25, "Dosa": 25,
    "Ice-Cream": 30, "Pulav": 50, "Drinks": 20
}
order_vars = {}

def login():
    username = user_entry.get()
    password = pass_entry.get()
    if username in USER_CREDENTIALS and USER_CREDENTIALS[username] == password:
        login_window.destroy()
        main_window()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password!")

def add_item():
    item = new_item_entry.get().strip()
    price = new_price_entry.get().strip()
    if item and price.isdigit():
        menu[item] = int(price)
        refresh_menu()
        new_item_entry.delete(0, tk.END)
        new_price_entry.delete(0, tk.END)
    else:
        messagebox.showerror("Error", "Enter valid item name and price!")

def remove_item():
    item = remove_item_entry.get().strip()
    if item in menu:
        del menu[item]
        refresh_menu()
    else:
        messagebox.showerror("Error", "Item not found in menu!")

def refresh_menu():
    menu_list.delete(0, tk.END)
    for item, price in menu.items():
        menu_list.insert(tk.END, f"{item}: Rs {price}")
    global order_vars
    order_vars = {item: tk.StringVar(value="0") for item in menu}
    update_order_fields()

def update_order_fields():
    for widget in order_frame.winfo_children():
        widget.destroy()
    
    tk.Label(order_frame, text="Order Items", font=("Arial", 14), bg="#F0F0F0").grid(row=0, column=0, columnspan=2)
    
    tk.Label(order_frame, text="Customer Name:").grid(row=1, column=0, padx=10, pady=5)
    tk.Entry(order_frame, textvariable=customer_name_var).grid(row=1, column=1, padx=10, pady=5)
    
    tk.Label(order_frame, text="Table Number:").grid(row=2, column=0, padx=10, pady=5)
    tk.Entry(order_frame, textvariable=table_number_var).grid(row=2, column=1, padx=10, pady=5)
    
    row = 3
    for item in menu:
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
    bill_text = f"Cafe Management System\n\nCustomer: {customer_name}\nTable: {table_number}\n\nBill Details:\n"
    
    for item, var in order_vars.items():
        qty = int(var.get())
        if qty > 0:
            total += menu[item] * qty
            bill_text += f"{item} x {qty} = Rs {menu[item] * qty}\n"
    
    if total == 0:
        messagebox.showerror("Error", "No items ordered!")
        return
    
    bill_text += f"\nTotal Bill: Rs {total}"
    messagebox.showinfo("Bill", bill_text)
    save_bill(bill_text)

def save_bill(bill_text):
    file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
    if file_path:
        with open(file_path, "w") as file:
            file.write(bill_text)
        messagebox.showinfo("Saved", f"Bill saved successfully!\n{file_path}")

def reset_order():
    customer_name_var.set("")
    table_number_var.set("")
    for var in order_vars.values():
        var.set("0")

def main_window():
    global menu_list, order_frame, customer_name_var, table_number_var, new_item_entry, new_price_entry, remove_item_entry
    
    root = tk.Tk()
    root.title("Cafe Management System")
    root.geometry("700x500")
    root.configure(bg="#F8F9FA")

    # set_background(root, "login_bg.jpg")  # Change "background.jpg" to your actual image file

    
    customer_name_var = tk.StringVar()
    table_number_var = tk.StringVar()
    
    tk.Label(root, text="Cafe Management System", font=("Arial", 18), bg="#5D6D7E", fg="white", pady=10).pack(fill=tk.X)
    
    menu_frame = tk.Frame(root, bg="#D6DBDF", padx=10, pady=10)
    menu_frame.pack(side=tk.LEFT, padx=20, pady=20, fill=tk.Y)
    
    tk.Label(menu_frame, text="Menu", font=("Arial", 14), bg="#ABB2B9", fg="black").pack()
    menu_list = tk.Listbox(menu_frame, height=10, width=30, bg="#F0F0F0")
    menu_list.pack()
    
    tk.Label(menu_frame, text="Add New Item").pack()
    new_item_entry = tk.Entry(menu_frame)
    new_item_entry.pack()
    new_price_entry = tk.Entry(menu_frame)
    new_price_entry.pack()
    tk.Button(menu_frame, text="Add to Menu", command=add_item, bg="#85C1E9").pack()
    
    tk.Label(menu_frame, text="Remove Item").pack()
    remove_item_entry = tk.Entry(menu_frame)
    remove_item_entry.pack()
    tk.Button(menu_frame, text="Remove from Menu", command=remove_item, bg="#EC7063").pack()
    
    order_frame = tk.Frame(root, bg="#F0F0F0", padx=20, pady=20)
    order_frame.pack(side=tk.RIGHT, padx=20, pady=20, fill=tk.BOTH, expand=True)
    
    refresh_menu()
    
    tk.Button(root, text="Logout", command=root.destroy, bg="#B03A2E", fg="white").pack(pady=10)
    
    root.mainloop()

login_window = tk.Tk()
login_window.title("Login")
login_window.geometry("300x200")

set_background(login_window, "login_bg.jpg")  # Change to your login background image


tk.Label(login_window, text="Username:").pack()
user_entry = tk.Entry(login_window)
user_entry.pack()

tk.Label(login_window, text="Password:").pack()
pass_entry = tk.Entry(login_window, show="*")
pass_entry.pack()

tk.Button(login_window, text="Login", command=login).pack()

login_window.mainloop()
