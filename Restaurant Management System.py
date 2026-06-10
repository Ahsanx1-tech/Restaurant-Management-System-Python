import tkinter as tk
from tkinter import messagebox, ttk

# DATA STORAGE 
menu = []
inventory = {
    'bread': 10, 'cheese': 10, 'tomato': 10, 
    'chicken': 10, 'beef': 10, 'lettuce': 10, 'fries': 10
}
orders = []
sales_total = 0.0
dish_popularity = {} 

# INVENTORY 

def add_to_inventory():
    item_name = ent_new_ing_name.get().lower().strip()
    try:
        qty = int(ent_new_ing_qty.get())
        if qty < 0: raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Enter a valid positive number.")
        return

    if item_name == "": return

    if item_name in inventory:
        inventory[item_name] += qty
    else:
        inventory[item_name] = qty
    
    update_inventory_list()
    ent_new_ing_name.delete(0, tk.END)
    ent_new_ing_qty.delete(0, tk.END)
    messagebox.showinfo("Inventory", f"Stock updated for {item_name}")

def update_inventory_list():
    listbox_inv.delete(0, tk.END)
    for item, qty in inventory.items():
        status = " (LOW STOCK!)" if qty < 5 else ""
        listbox_inv.insert(tk.END, f"{item.capitalize()}: {qty}{status}")

# MENU MANAGEMENT 

def add_dish():
    name = ent_dish_name.get().strip()
    cat = ent_dish_cat.get().strip()
    try:
        price = float(ent_dish_price.get())
        ings = [i.strip().lower() for i in ent_dish_ing.get().split(',')]
        if name == "" or price < 0: raise ValueError
        
        menu.append({"name": name, "category": cat, "price": price, "ingredients": ings})
        update_menu_ui()
        messagebox.showinfo("Success", f"{name} added to menu.")
    except ValueError:
        messagebox.showerror("Error", "Check dish details and price.")

def remove_dish():
    selected = listbox_menu.curselection()
    if selected:
        index = selected[0]
        name = menu[index]['name']
        del menu[index]
        update_menu_ui()
        messagebox.showinfo("Removed", f"{name} deleted from menu.")

def update_dish_price():
    selected = listbox_menu.curselection()
    if selected:
        index = selected[0]
        try:
            new_p = float(ent_dish_price.get())
            menu[index]['price'] = new_p
            update_menu_ui()
            messagebox.showinfo("Updated", "Price updated successfully!")
        except:
            messagebox.showerror("Error", "Enter new price in the Price box first.")

def update_menu_ui():
    listbox_menu.delete(0, tk.END)
    for d in menu:
        listbox_menu.insert(tk.END, f"{d['name']} ({d['category']}) - ${d['price']:.2f}")
    combo_dishes['values'] = [d['name'] for d in menu]

# ORDERING 

def place_order():
    global sales_total
    table = ent_order_table.get()
    dish_name = combo_dishes.get()
    try:
        qty = int(ent_order_qty.get())
        if qty <= 0: raise ValueError
    except:
        messagebox.showerror("Error", "Enter valid quantity.")
        return

    dish = next((d for d in menu if d['name'] == dish_name), None)

    if dish:
        # Check stock
        for ing in dish['ingredients']:
            if inventory.get(ing, 0) < qty:
                messagebox.showerror("Out of Stock", f"Not enough {ing}!")
                return
        
        # Deduct stock
        for ing in dish['ingredients']:
            inventory[ing] -= qty

        # Discount Logic 
        price = dish['price']
        if dish['category'].lower() == "dessert":
            price *= 0.90
        
        total = (price * qty) * 1.10 # 10% Tax
        sales_total += total
        dish_popularity[dish_name] = dish_popularity.get(dish_name, 0) + qty
        
        update_inventory_list()
        messagebox.showinfo("Receipt", f"Order placed!\nTotal: ${total:.2f}")
    else:
        messagebox.showerror("Error", "Select a dish.")

# REPORT 

def show_report():
    report_area.delete("1.0", tk.END)
    report_area.insert(tk.END, f"--- SALES REPORT ---\nTotal Revenue: ${sales_total:.2f}\n")
    
    # Best and Least Popular
    if dish_popularity:
        best = max(dish_popularity, key=dish_popularity.get)
        least = min(dish_popularity, key=dish_popularity.get)
        report_area.insert(tk.END, f"Best Seller: {best}\nLeast Popular: {least}\n\n")
    
    report_area.insert(tk.END, "--- INVENTORY REPORT ---\n")
    for item, qty in inventory.items():
        status = " [RESTOCK NEEDED]" if qty < 5 else ""
        report_area.insert(tk.END, f"{item.capitalize()}: {qty}{status}\n")

    report_area.insert(tk.END, "\n--- FORECASTING ---\n")
    if dish_popularity:
        report_area.insert(tk.END, f"Based on trends, expect high demand for {best}.\nSuggest restocking ingredients for {best} immediately.")
    else:
        report_area.insert(tk.END, "Not enough data for forecasting yet.")

# GUI 

root = tk.Tk()
root.title("Restaurant System")
root.geometry("600x650")

tabs = ttk.Notebook(root)
tab1, tab2, tab3, tab4 = ttk.Frame(tabs), ttk.Frame(tabs), ttk.Frame(tabs), ttk.Frame(tabs)
tabs.add(tab1, text="Menu"), tabs.add(tab2, text="Inventory"), tabs.add(tab3, text="Orders"), tabs.add(tab4, text="Reports")
tabs.pack(expand=1, fill="both")

# MENU
tk.Label(tab1, text="Manage Menu Items", font=("Arial", 10, "bold")).pack(pady=5)
ent_dish_name = tk.Entry(tab1); ent_dish_name.insert(0, "Dish Name"); ent_dish_name.pack()
ent_dish_cat = tk.Entry(tab1); ent_dish_cat.insert(0, "Category"); ent_dish_cat.pack()
ent_dish_price = tk.Entry(tab1); ent_dish_price.insert(0, "Price"); ent_dish_price.pack()
ent_dish_ing = tk.Entry(tab1); ent_dish_ing.insert(0, "Ingredients (comma separated)"); ent_dish_ing.pack()

btn_frame = tk.Frame(tab1)
btn_frame.pack(pady=5)
tk.Button(btn_frame, text="Add", command=add_dish, bg="green", fg="white").grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Update Price", command=update_dish_price, bg="orange").grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Remove", command=remove_dish, bg="red", fg="white").grid(row=0, column=2, padx=5)

listbox_menu = tk.Listbox(tab1, width=60, height=10); listbox_menu.pack(pady=5)

# INVENTORY
tk.Label(tab2, text="Restock / Add New Ingredients", font=("Arial", 10, "bold")).pack(pady=5)
ent_new_ing_name = tk.Entry(tab2); ent_new_ing_name.pack()
ent_new_ing_qty = tk.Entry(tab2); ent_new_ing_qty.pack()
tk.Button(tab2, text="Update Stock", command=add_to_inventory, bg="blue", fg="white").pack(pady=5)
listbox_inv = tk.Listbox(tab2, width=50, height=15); listbox_inv.pack(); update_inventory_list()

# ORDERS
tk.Label(tab3, text="Table Order Selection", font=("Arial", 10, "bold")).pack(pady=10)
ent_order_table = tk.Entry(tab3); ent_order_table.insert(0, "Table #"); ent_order_table.pack()
combo_dishes = ttk.Combobox(tab3, state="readonly"); combo_dishes.pack(pady=5)
ent_order_qty = tk.Entry(tab3); ent_order_qty.insert(0, "1"); ent_order_qty.pack()
tk.Button(tab3, text="Place Order", command=place_order, bg="green", fg="white", height=2, width=15).pack(pady=20)

# REPORTS
tk.Button(tab4, text="Refresh Report & Analytics", command=show_report, font=("Arial", 10, "bold")).pack(pady=10)
report_area = tk.Text(tab4, height=25, width=70); report_area.pack()

root.mainloop()