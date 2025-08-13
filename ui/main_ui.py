# ui/main_ui.py - Main GUI Interface Components
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sys
import os
from datetime import datetime

# Add utils to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))

from calculator import BillingCalculator
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

class RestaurantBillingGUI:
    def __init__(self, root, db_manager):
        self.root = root
        self.db_manager = db_manager
        self.calculator = BillingCalculator()
        
        # Configure main window
        self.root.title("Restaurant Billing System")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f0f0f0')
        self.root.resizable(True, True)
        
        # Variables
        self.order_type_var = tk.StringVar(value="Dine-In")
        self.payment_method_var = tk.StringVar(value="Cash")
        self.discount_var = tk.StringVar(value="0")
        self.selected_category = tk.StringVar(value="All")
        
        # Create GUI components
        self.create_styles()
        self.create_menu_bar()
        self.create_main_interface()
        self.load_menu_data()
        
        # Bind events
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_styles(self):
        """Create custom styles for ttk widgets"""
        self.style = ttk.Style()
        
        # Configure styles
        self.style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        self.style.configure('Heading.TLabel', font=('Arial', 12, 'bold'))
        self.style.configure('Info.TLabel', font=('Arial', 10))
        self.style.configure('Total.TLabel', font=('Arial', 14, 'bold'), foreground='green')
    
    def create_menu_bar(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Order", command=self.new_order)
        file_menu.add_separator()
        file_menu.add_command(label="Export Orders", command=self.export_orders)
        file_menu.add_command(label="Export Items", command=self.export_items)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Daily Report", command=self.show_daily_report)
        view_menu.add_command(label="Popular Items", command=self.show_popular_items)
        view_menu.add_command(label="Sales Summary", command=self.show_sales_summary)
        
        # Admin menu
        admin_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Admin", menu=admin_menu)
        admin_menu.add_command(label="Manage Menu", command=self.manage_menu)
        admin_menu.add_command(label="Database Info", command=self.show_db_info)
    
    def create_main_interface(self):
        """Create main interface layout"""
        # Main container
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(1, weight=1)
        main_container.rowconfigure(1, weight=1)
        
        # Title
        title_frame = ttk.Frame(main_container)
        title_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(title_frame, text="Restaurant Billing System", 
                 style='Title.TLabel').pack(side=tk.LEFT)
        
        # Order info frame
        info_frame = ttk.Frame(title_frame)
        info_frame.pack(side=tk.RIGHT)
        
        ttk.Label(info_frame, text="Order Type:").grid(row=0, column=0, padx=5)
        order_type_combo = ttk.Combobox(info_frame, textvariable=self.order_type_var,
                                       values=["Dine-In", "Takeaway"], width=10)
        order_type_combo.grid(row=0, column=1, padx=5)
        
        # Create three main sections
        self.create_menu_section(main_container)
        self.create_order_section(main_container)
        self.create_billing_section(main_container)
    
    def create_menu_section(self, parent):
        """Create menu section"""
        menu_frame = ttk.LabelFrame(parent, text="Menu", padding="10")
        menu_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Category filter
        filter_frame = ttk.Frame(menu_frame)
        filter_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(filter_frame, text="Category:").pack(side=tk.LEFT)
        self.category_combo = ttk.Combobox(filter_frame, textvariable=self.selected_category,
                                          width=15)
        self.category_combo.pack(side=tk.LEFT, padx=(5, 0))
        self.category_combo.bind('<<ComboboxSelected>>', self.filter_menu)
        
        # Menu treeview
        columns = ('Name', 'Category', 'Price', 'GST%')
        self.menu_tree = ttk.Treeview(menu_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        self.menu_tree.heading('Name', text='Item Name')
        self.menu_tree.heading('Category', text='Category')
        self.menu_tree.heading('Price', text='Price')
        self.menu_tree.heading('GST%', text='GST%')
        
        self.menu_tree.column('Name', width=200)
        self.menu_tree.column('Category', width=120)
        self.menu_tree.column('Price', width=80)
        self.menu_tree.column('GST%', width=60)
        
        # Scrollbar for menu
        menu_scrollbar = ttk.Scrollbar(menu_frame, orient=tk.VERTICAL, command=self.menu_tree.yview)
        self.menu_tree.configure(yscrollcommand=menu_scrollbar.set)
        
        self.menu_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        menu_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # Add to order controls
        controls_frame = ttk.Frame(menu_frame)
        controls_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Label(controls_frame, text="Quantity:").grid(row=0, column=0, padx=5)
        self.quantity_var = tk.StringVar(value="1")
        quantity_spin = ttk.Spinbox(controls_frame, from_=1, to=20, textvariable=self.quantity_var, width=5)
        quantity_spin.grid(row=0, column=1, padx=5)
        
        add_button = ttk.Button(controls_frame, text="Add to Order", command=self.add_to_order)
        add_button.grid(row=0, column=2, padx=10)
        
        # Configure grid weights
        menu_frame.columnconfigure(0, weight=1)
        menu_frame.rowconfigure(1, weight=1)
    
    def create_order_section(self, parent):
        """Create current order section"""
        order_frame = ttk.LabelFrame(parent, text="Current Order", padding="10")
        order_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # Order treeview
        order_columns = ('Item', 'Qty', 'Price', 'Total')
        self.order_tree = ttk.Treeview(order_frame, columns=order_columns, show='headings', height=15)
        
        # Configure columns
        for col in order_columns:
            self.order_tree.heading(col, text=col)
        
        self.order_tree.column('Item', width=200)
        self.order_tree.column('Qty', width=60)
        self.order_tree.column('Price', width=80)
        self.order_tree.column('Total', width=80)
        
        # Scrollbar for order
        order_scrollbar = ttk.Scrollbar(order_frame, orient=tk.VERTICAL, command=self.order_tree.yview)
        self.order_tree.configure(yscrollcommand=order_scrollbar.set)
        
        self.order_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        order_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Order controls
        order_controls = ttk.Frame(order_frame)
        order_controls.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(order_controls, text="Update Qty", command=self.update_quantity).pack(side=tk.LEFT, padx=5)
        ttk.Button(order_controls, text="Remove Item", command=self.remove_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(order_controls, text="Clear All", command=self.clear_order).pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        order_frame.columnconfigure(0, weight=1)
        order_frame.rowconfigure(0, weight=1)
    
    def create_billing_section(self, parent):
        """Create billing section"""
        billing_frame = ttk.LabelFrame(parent, text="Billing", padding="10")
        billing_frame.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        # Bill summary
        summary_frame = ttk.Frame(billing_frame)
        summary_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Labels for bill amounts
        self.subtotal_label = ttk.Label(summary_frame, text="Subtotal: ₹0.00", style='Info.TLabel')
        self.subtotal_label.grid(row=0, column=0, sticky=tk.W, pady=2)
        
        self.gst_label = ttk.Label(summary_frame, text="GST: ₹0.00", style='Info.TLabel')
        self.gst_label.grid(row=1, column=0, sticky=tk.W, pady=2)
        
        # Discount section
        discount_frame = ttk.Frame(summary_frame)
        discount_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(discount_frame, text="Discount (%):").grid(row=0, column=0, sticky=tk.W)
        discount_entry = ttk.Entry(discount_frame, textvariable=self.discount_var, width=10)
        discount_entry.grid(row=0, column=1, sticky=tk.E, padx=(5, 0))
        discount_entry.bind('<KeyRelease>', self.calculate_total)
        
        self.discount_amount_label = ttk.Label(summary_frame, text="Discount: ₹0.00", style='Info.TLabel')
        self.discount_amount_label.grid(row=3, column=0, sticky=tk.W, pady=2)
        
        # Total
        self.total_label = ttk.Label(summary_frame, text="Total: ₹0.00", style='Total.TLabel')
        self.total_label.grid(row=4, column=0, sticky=tk.W, pady=10)
        
        # Payment section
        payment_frame = ttk.LabelFrame(billing_frame, text="Payment", padding="10")
        payment_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(payment_frame, text="Method:").grid(row=0, column=0, sticky=tk.W)
        payment_combo = ttk.Combobox(payment_frame, textvariable=self.payment_method_var,
                                    values=["Cash", "Card", "UPI"], width=10)
        payment_combo.grid(row=0, column=1, sticky=tk.E, padx=(5, 0))
        
        # Action buttons
        button_frame = ttk.Frame(billing_frame)
        button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=20)
        
        ttk.Button(button_frame, text="Generate Bill", command=self.generate_bill).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Print Bill", command=self.print_bill).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Save Draft", command=self.save_draft).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="New Order", command=self.new_order).pack(fill=tk.X, pady=2)
        
        # Configure grid weights
        summary_frame.columnconfigure(0, weight=1)
        payment_frame.columnconfigure(1, weight=1)
    
    def load_menu_data(self):
        """Load menu data into treeview"""
        # Get categories
        categories = ["All"] + self.db_manager.get_categories()
        self.category_combo['values'] = categories
        
        # Load all menu items
        self.refresh_menu()
    
    def refresh_menu(self):
        """Refresh menu display"""
        # Clear existing items
        for item in self.menu_tree.get_children():
            self.menu_tree.delete(item)
        
        # Get menu items
        if self.selected_category.get() == "All":
            menu_items = self.db_manager.get_menu_items()
        else:
            menu_items = self.db_manager.get_menu_items(self.selected_category.get())
        
        # Insert items
        for item in menu_items:
            self.menu_tree.insert('', tk.END, values=(
                item[1],  # name
                item[2],  # category
                f"₹{item[3]:.2f}",  # price
                f"{item[4]}%"  # gst
            ))
    
    def filter_menu(self, event=None):
        """Filter menu by category"""
        self.refresh_menu()
    
    def add_to_order(self):
        """Add selected menu item to order"""
        selection = self.menu_tree.selection()
        if not selection:
            messagebox.showwarning("Selection Required", "Please select a menu item first.")
            return
        
        # Get item details
        item_values = self.menu_tree.item(selection[0])['values']
        item_name = item_values[0]
        item_price = float(item_values[2].replace('₹', ''))
        gst_rate = float(item_values[3].replace('%', ''))
        quantity = int(self.quantity_var.get())
        
        # Add to calculator
        self.calculator.add_item(item_name, item_price, quantity, gst_rate)
        
        # Refresh order display
        self.refresh_order_display()
        self.calculate_total()
        
        # Reset quantity
        self.quantity_var.set("1")
    
    def refresh_order_display(self):
        """Refresh order display"""
        # Clear existing items
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        
        # Add current order items
        for item in self.calculator.items:
            self.order_tree.insert('', tk.END, values=(
                item['name'],
                item['quantity'],
                f"₹{item['price']:.2f}",
                f"₹{item['total']:.2f}"
            ))
    
    def update_quantity(self):
        """Update quantity of selected item"""
        selection = self.order_tree.selection()
        if not selection:
            messagebox.showwarning("Selection Required", "Please select an order item first.")
            return
        
        # Get new quantity from user
        new_qty = tk.simpledialog.askinteger("Update Quantity", "Enter new quantity:", 
                                           minvalue=1, maxvalue=20)
        if new_qty:
            item_index = self.order_tree.index(selection[0])
            self.calculator.update_item_quantity(item_index, new_qty)
            self.refresh_order_display()
            self.calculate_total()
    
    def remove_item(self):
        """Remove selected item from order"""
        selection = self.order_tree.selection()
        if not selection:
            messagebox.showwarning("Selection Required", "Please select an order item to remove.")
            return
        
        item_index = self.order_tree.index(selection[0])
        self.calculator.remove_item(item_index)
        self.refresh_order_display()
        self.calculate_total()
    
    def clear_order(self):
        """Clear all items from order"""
        if messagebox.askyesno("Confirm", "Clear all items from order?"):
            self.calculator.clear_bill()
            self.refresh_order_display()
            self.calculate_total()
    
    def calculate_total(self, event=None):
        """Calculate and update bill totals"""
        try:
            # Set discount
            discount = float(self.discount_var.get() or 0)
            self.calculator.set_discount(discount)
            
            # Get bill summary
            summary = self.calculator.get_bill_summary()
            
            # Update labels
            self.subtotal_label.config(text=f"Subtotal: ₹{summary['subtotal']:.2f}")
            self.gst_label.config(text=f"GST: ₹{summary['gst_total']:.2f}")
            self.discount_amount_label.config(text=f"Discount: ₹{summary['discount_amount']:.2f}")
            self.total_label.config(text=f"Total: ₹{summary['final_total']:.2f}")
            
        except ValueError:
            pass
    
    def generate_bill(self):
        """Generate and save bill"""
        if not self.calculator.items:
            messagebox.showwarning("Empty Order", "Please add items to the order first.")
            return
        
        # Validate bill
        is_valid, errors = self.calculator.validate_bill()
        if not is_valid:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
        
        try:
            # Get bill summary
            summary = self.calculator.get_bill_summary()
            
            # Prepare order data
            now = datetime.now()
            order_data = (
                now.strftime("%Y-%m-%d"),  # order_date
                now.strftime("%H:%M:%S"),  # order_time
                self.order_type_var.get(),  # order_type
                summary['subtotal'],  # subtotal
                summary['gst_total'],  # gst_amount
                summary['discount_amount'],  # discount
                summary['final_total'],  # total_amount
                self.payment_method_var.get()  # payment_method
            )
            
            # Prepare order items with GST rates
            order_items = []
            for item in self.calculator.items:
                order_items.append({
                    'name': item['name'],
                    'quantity': item['quantity'],
                    'price': item['price'],
                    'total': item['total'],
                    'gst_rate': item['gst_rate']
                })
            
            # Save to database
            order_id = self.db_manager.save_order(order_data, order_items)
            
            if order_id:
                # Generate PDF
                self.create_pdf_bill(order_id, summary, now)
                
                # Clear order
                self.new_order()
                
                messagebox.showinfo("Success", f"Bill generated successfully!\nOrder ID: {order_id}")
            else:
                messagebox.showerror("Error", "Failed to save order to database.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error generating bill: {str(e)}")
    
    def create_pdf_bill(self, order_id, summary, timestamp):
        """Create PDF bill"""
        os.makedirs('data', exist_ok=True)
        filename = f"data/bill_{order_id}_{timestamp.strftime('%Y%m%d_%H%M%S')}.pdf"
        
        try:
            c = canvas.Canvas(filename, pagesize=letter)
            width, height = letter
            
            # Header
            c.setFont("Helvetica-Bold", 20)
            c.drawString(200, height - 50, "Restaurant Billing System")
            
            c.setFont("Helvetica", 12)
            c.drawString(50, height - 80, f"Order ID: {order_id}")
            c.drawString(50, height - 100, f"Date: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            c.drawString(50, height - 120, f"Type: {self.order_type_var.get()}")
            c.drawString(50, height - 140, f"Payment: {self.payment_method_var.get()}")
            
            # Table header
            y = height - 180
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y, "Item")
            c.drawString(250, y, "Qty")
            c.drawString(300, y, "Rate")
            c.drawString(370, y, "GST%")
            c.drawString(420, y, "Amount")
            
            # Items
            y -= 20
            c.setFont("Helvetica", 10)
            
            for item in self.calculator.items:
                c.drawString(50, y, item['name'][:25])  # Truncate long names
                c.drawString(250, y, str(item['quantity']))
                c.drawString(300, y, f"₹{item['price']:.2f}")
                c.drawString(370, y, f"{item['gst_rate']}%")
                c.drawString(420, y, f"₹{item['total']:.2f}")
                y -= 15
            
            # Totals
            y -= 20
            c.setFont("Helvetica", 12)
            c.drawString(300, y, f"Subtotal:")
            c.drawString(420, y, f"₹{summary['subtotal']:.2f}")
            y -= 15
            
            c.drawString(300, y, f"GST Total:")
            c.drawString(420, y, f"₹{summary['gst_total']:.2f}")
            y -= 15
            
            if summary['discount_amount'] > 0:
                c.drawString(300, y, f"Discount:")
                c.drawString(420, y, f"-₹{summary['discount_amount']:.2f}")
                y -= 15
            
            c.setFont("Helvetica-Bold", 14)
            c.drawString(300, y, f"Total:")
            c.drawString(420, y, f"₹{summary['final_total']:.2f}")
            
            # Footer
            c.setFont("Helvetica", 8)
            c.drawString(50, 50, "Thank you for your business!")
            c.drawString(50, 35, "Generated by Restaurant Billing System")
            
            c.save()
            
        except Exception as e:
            messagebox.showerror("PDF Error", f"Error creating PDF: {str(e)}")
    
    def print_bill(self):
        """Print current bill (placeholder)"""
        if not self.calculator.items:
            messagebox.showwarning("Empty Order", "No items to print.")
            return
        
        messagebox.showinfo("Print", "Print functionality would be implemented here.\nPDF will be generated instead.")
        # In a real implementation, you would send the bill to a printer
    
    def save_draft(self):
        """Save current order as draft"""
        if not self.calculator.items:
            messagebox.showwarning("Empty Order", "No items to save.")
            return
        
        # This could save to a drafts table or file
        messagebox.showinfo("Draft", "Draft saving functionality would be implemented here.")
    
    def new_order(self):
        """Start a new order"""
        if self.calculator.items:
            if not messagebox.askyesno("New Order", "Current order will be cleared. Continue?"):
                return
        
        self.calculator.clear_bill()
        self.discount_var.set("0")
        self.order_type_var.set("Dine-In")
        self.payment_method_var.set("Cash")
        self.refresh_order_display()
        self.calculate_total()
    
    # Report and export methods
    def show_daily_report(self):
        """Show daily sales report"""
        report_window = tk.Toplevel(self.root)
        report_window.title("Daily Report")
        report_window.geometry("600x400")
        
        # Get today's data
        today = datetime.now().strftime("%Y-%m-%d")
        orders = self.db_manager.get_orders_by_date(today)
        daily_summary = self.db_manager.get_daily_sales(today)
        
        # Create report display
        text_widget = tk.Text(report_window, wrap=tk.WORD, padx=10, pady=10)
        scrollbar = ttk.Scrollbar(report_window, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Generate report content
        report_content = f"DAILY SALES REPORT - {today}\n"
        report_content += "=" * 50 + "\n\n"
        
        if daily_summary:
            report_content += f"Total Orders: {daily_summary[1]}\n"
            report_content += f"Total Revenue: ₹{daily_summary[2]:.2f}\n"
            report_content += f"Total GST: ₹{daily_summary[3]:.2f}\n"
            report_content += f"Cash Sales: ₹{daily_summary[4]:.2f}\n"
            report_content += f"Card Sales: ₹{daily_summary[5]:.2f}\n"
            report_content += f"UPI Sales: ₹{daily_summary[6]:.2f}\n\n"
        else:
            report_content += "No sales data for today.\n\n"
        
        report_content += "ORDER DETAILS:\n"
        report_content += "-" * 30 + "\n"
        
        for order in orders:
            report_content += f"Order #{order[0]} - {order[2]} - {order[3]} - ₹{order[7]:.2f} ({order[8]})\n"
        
        text_widget.insert(tk.END, report_content)
        text_widget.config(state=tk.DISABLED)
    
    def show_popular_items(self):
        """Show popular items report"""
        popular_window = tk.Toplevel(self.root)
        popular_window.title("Popular Items")
        popular_window.geometry("500x400")
        
        # Get popular items
        popular_items = self.db_manager.get_popular_items(30)
        
        # Create treeview
        columns = ('Item', 'Quantity', 'Sales', 'Orders')
        tree = ttk.Treeview(popular_window, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Add data
        for item in popular_items:
            tree.insert('', tk.END, values=(
                item[0], item[1], f"₹{item[2]:.2f}", item[3]
            ))
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def show_sales_summary(self):
        """Show sales summary for date range"""
        summary_window = tk.Toplevel(self.root)
        summary_window.title("Sales Summary")
        summary_window.geometry("400x300")
        
        # Date selection frame
        date_frame = ttk.Frame(summary_window, padding="10")
        date_frame.pack(fill=tk.X)
        
        ttk.Label(date_frame, text="From:").grid(row=0, column=0, padx=5)
        start_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(date_frame, textvariable=start_date, width=12).grid(row=0, column=1, padx=5)
        
        ttk.Label(date_frame, text="To:").grid(row=0, column=2, padx=5)
        end_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(date_frame, textvariable=end_date, width=12).grid(row=0, column=3, padx=5)
        
        def generate_summary():
            summary = self.db_manager.get_sales_summary(start_date.get(), end_date.get())
            
            summary_text = f"Sales Summary ({start_date.get()} to {end_date.get()})\n"
            summary_text += "=" * 50 + "\n\n"
            summary_text += f"Total Orders: {summary[0] or 0}\n"
            summary_text += f"Total Revenue: ₹{summary[1] or 0:.2f}\n"
            summary_text += f"Total GST: ₹{summary[2] or 0:.2f}\n"
            summary_text += f"Average Order: ₹{summary[3] or 0:.2f}\n\n"
            summary_text += "Payment Breakdown:\n"
            summary_text += f"Cash: ₹{summary[4] or 0:.2f}\n"
            summary_text += f"Card: ₹{summary[5] or 0:.2f}\n"
            summary_text += f"UPI: ₹{summary[6] or 0:.2f}\n"
            
            result_text.config(state=tk.NORMAL)
            result_text.delete(1.0, tk.END)
            result_text.insert(tk.END, summary_text)
            result_text.config(state=tk.DISABLED)
        
        ttk.Button(date_frame, text="Generate", command=generate_summary).grid(row=0, column=4, padx=10)
        
        # Result text area
        result_text = tk.Text(summary_window, wrap=tk.WORD, padx=10, pady=10)
        result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def manage_menu(self):
        """Menu management window"""
        menu_window = tk.Toplevel(self.root)
        menu_window.title("Manage Menu")
        menu_window.geometry("600x500")
        
        # Add item frame
        add_frame = ttk.LabelFrame(menu_window, text="Add New Item", padding="10")
        add_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Form fields
        ttk.Label(add_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=5)
        name_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=name_var, width=20).grid(row=0, column=1, padx=5)
        
        ttk.Label(add_frame, text="Category:").grid(row=0, column=2, sticky=tk.W, padx=5)
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(add_frame, textvariable=category_var, width=15)
        category_combo['values'] = self.db_manager.get_categories()
        category_combo.grid(row=0, column=3, padx=5)
        
        ttk.Label(add_frame, text="Price:").grid(row=1, column=0, sticky=tk.W, padx=5)
        price_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=price_var, width=10).grid(row=1, column=1, padx=5)
        
        ttk.Label(add_frame, text="GST%:").grid(row=1, column=2, sticky=tk.W, padx=5)
        gst_var = tk.StringVar(value="5")
        ttk.Entry(add_frame, textvariable=gst_var, width=5).grid(row=1, column=3, padx=5)
        
        def add_item():
            try:
                name = name_var.get().strip()
                category = category_var.get().strip()
                price = float(price_var.get())
                gst = float(gst_var.get())
                
                if not name or not category:
                    messagebox.showerror("Error", "Name and category are required.")
                    return
                
                if self.db_manager.add_menu_item(name, category, price, gst):
                    messagebox.showinfo("Success", "Item added successfully!")
                    name_var.set("")
                    price_var.set("")
                    self.refresh_menu()
                else:
                    messagebox.showerror("Error", "Item already exists or database error.")
            
            except ValueError:
                messagebox.showerror("Error", "Invalid price or GST value.")
        
        ttk.Button(add_frame, text="Add Item", command=add_item).grid(row=2, column=0, columnspan=4, pady=10)
    
    def show_db_info(self):
        """Show database information"""
        info_window = tk.Toplevel(self.root)
        info_window.title("Database Information")
        info_window.geometry("400x300")
        
        info_text = tk.Text(info_window, wrap=tk.WORD, padx=10, pady=10)
        info_text.pack(fill=tk.BOTH, expand=True)
        
        # Get database stats
        self.db_manager.cursor.execute("SELECT COUNT(*) FROM menu")
        menu_count = self.db_manager.cursor.fetchone()[0]
        
        self.db_manager.cursor.execute("SELECT COUNT(*) FROM orders")
        order_count = self.db_manager.cursor.fetchone()[0]
        
        self.db_manager.cursor.execute("SELECT SUM(total_amount) FROM orders")
        total_revenue = self.db_manager.cursor.fetchone()[0] or 0
        
        info_content = f"DATABASE INFORMATION\n"
        info_content += "=" * 30 + "\n\n"
        info_content += f"Database Path: {self.db_manager.db_path}\n"
        info_content += f"Menu Items: {menu_count}\n"
        info_content += f"Total Orders: {order_count}\n"
        info_content += f"Total Revenue: ₹{total_revenue:.2f}\n\n"
        info_content += "Tables:\n"
        info_content += "- menu\n"
        info_content += "- orders\n"
        info_content += "- order_items\n"
        info_content += "- daily_sales\n"
        
        info_text.insert(tk.END, info_content)
        info_text.config(state=tk.DISABLED)
    
    def export_orders(self):
        """Export orders to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Orders"
        )
        
        if filename:
            try:
                count = self.db_manager.export_orders_to_csv(filename)
                messagebox.showinfo("Export Success", f"Exported {count} orders to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting orders: {str(e)}")
    
    def export_items(self):
        """Export order items to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Order Items"
        )
        
        if filename:
            try:
                import csv
                
                self.db_manager.cursor.execute('''
                    SELECT oi.order_id, o.order_date, o.order_time, oi.item_name, 
                           oi.quantity, oi.unit_price, oi.total_price, oi.gst_rate
                    FROM order_items oi
                    JOIN orders o ON oi.order_id = o.id
                    ORDER BY o.order_date DESC, oi.order_id DESC
                ''')
                
                items = self.db_manager.cursor.fetchall()
                
                with open(filename, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(['Order ID', 'Date', 'Time', 'Item', 'Quantity', 
                                   'Unit Price', 'Total', 'GST Rate'])
                    writer.writerows(items)
                
                messagebox.showinfo("Export Success", f"Exported {len(items)} items to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting items: {str(e)}")
    
    def on_closing(self):
        """Handle application closing"""
        if self.calculator.items:
            if not messagebox.askyesno("Exit", "There are unsaved items. Exit anyway?"):
                return
        
        self.db_manager.close_connection()
        self.root.destroy()


# Additional utility dialogs and windows
class ReportsWindow:
    """Separate window for detailed reports"""
    
    def __init__(self, parent, db_manager):
        self.parent = parent
        self.db_manager = db_manager
        self.window = tk.Toplevel(parent)
        self.window.title("Reports Dashboard")
        self.window.geometry("800x600")
        
        self.create_reports_interface()
    
    def create_reports_interface(self):
        """Create reports interface"""
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Daily report tab
        self.create_daily_tab(notebook)
        
        # Weekly report tab
        self.create_weekly_tab(notebook)
        
        # Monthly report tab
        self.create_monthly_tab(notebook)
        
        # Custom report tab
        self.create_custom_tab(notebook)
    
    def create_daily_tab(self, notebook):
        """Create daily report tab"""
        daily_frame = ttk.Frame(notebook)
        notebook.add(daily_frame, text="Daily")
        
        # Date selection
        date_frame = ttk.Frame(daily_frame)
        date_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(date_frame, text="Date:").pack(side=tk.LEFT)
        self.daily_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(date_frame, textvariable=self.daily_date, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(date_frame, text="Generate", command=self.generate_daily_report).pack(side=tk.LEFT, padx=5)
        
        # Report display
        self.daily_text = tk.Text(daily_frame, wrap=tk.WORD)
        scrollbar_daily = ttk.Scrollbar(daily_frame, orient=tk.VERTICAL, command=self.daily_text.yview)
        self.daily_text.configure(yscrollcommand=scrollbar_daily.set)
        
        self.daily_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        scrollbar_daily.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    
    def create_weekly_tab(self, notebook):
        """Create weekly report tab"""
        weekly_frame = ttk.Frame(notebook)
        notebook.add(weekly_frame, text="Weekly")
        
        # Week selection
        week_frame = ttk.Frame(weekly_frame)
        week_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(week_frame, text="Start Date:").pack(side=tk.LEFT)
        self.week_start = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(week_frame, textvariable=self.week_start, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(week_frame, text="Generate", command=self.generate_weekly_report).pack(side=tk.LEFT, padx=5)
        
        # Report display
        self.weekly_text = tk.Text(weekly_frame, wrap=tk.WORD)
        scrollbar_weekly = ttk.Scrollbar(weekly_frame, orient=tk.VERTICAL, command=self.weekly_text.yview)
        self.weekly_text.configure(yscrollcommand=scrollbar_weekly.set)
        
        self.weekly_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        scrollbar_weekly.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    
    def create_monthly_tab(self, notebook):
        """Create monthly report tab"""
        monthly_frame = ttk.Frame(notebook)
        notebook.add(monthly_frame, text="Monthly")
        
        # Month selection
        month_frame = ttk.Frame(monthly_frame)
        month_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(month_frame, text="Month (YYYY-MM):").pack(side=tk.LEFT)
        self.month_var = tk.StringVar(value=datetime.now().strftime("%Y-%m"))
        ttk.Entry(month_frame, textvariable=self.month_var, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(month_frame, text="Generate", command=self.generate_monthly_report).pack(side=tk.LEFT, padx=5)
        
        # Report display
        self.monthly_text = tk.Text(monthly_frame, wrap=tk.WORD)
        scrollbar_monthly = ttk.Scrollbar(monthly_frame, orient=tk.VERTICAL, command=self.monthly_text.yview)
        self.monthly_text.configure(yscrollcommand=scrollbar_monthly.set)
        
        self.monthly_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        scrollbar_monthly.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    
    def create_custom_tab(self, notebook):
        """Create custom report tab"""
        custom_frame = ttk.Frame(notebook)
        notebook.add(custom_frame, text="Custom")
        
        # Date range selection
        range_frame = ttk.Frame(custom_frame)
        range_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(range_frame, text="From:").pack(side=tk.LEFT)
        self.custom_start = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(range_frame, textvariable=self.custom_start, width=12).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(range_frame, text="To:").pack(side=tk.LEFT)
        self.custom_end = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(range_frame, textvariable=self.custom_end, width=12).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(range_frame, text="Generate", command=self.generate_custom_report).pack(side=tk.LEFT, padx=5)
        
        # Report display
        self.custom_text = tk.Text(custom_frame, wrap=tk.WORD)
        scrollbar_custom = ttk.Scrollbar(custom_frame, orient=tk.VERTICAL, command=self.custom_text.yview)
        self.custom_text.configure(yscrollcommand=scrollbar_custom.set)
        
        self.custom_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        scrollbar_custom.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    
    def generate_daily_report(self):
        """Generate daily report"""
        date = self.daily_date.get()
        orders = self.db_manager.get_orders_by_date(date)
        daily_summary = self.db_manager.get_daily_sales(date)
        
        report = f"DAILY SALES REPORT - {date}\n"
        report += "=" * 50 + "\n\n"
        
        if daily_summary:
            report += f"Summary:\n"
            report += f"Total Orders: {daily_summary[1]}\n"
            report += f"Total Revenue: ₹{daily_summary[2]:.2f}\n"
            report += f"Total GST: ₹{daily_summary[3]:.2f}\n"
            report += f"Payment Breakdown:\n"
            report += f"  Cash: ₹{daily_summary[4]:.2f}\n"
            report += f"  Card: ₹{daily_summary[5]:.2f}\n"
            report += f"  UPI: ₹{daily_summary[6]:.2f}\n\n"
        
        report += "Order Details:\n"
        report += "-" * 30 + "\n"
        
        for order in orders:
            report += f"#{order[0]} | {order[2]} | {order[3]} | ₹{order[7]:.2f} | {order[8]}\n"
        
        self.daily_text.delete(1.0, tk.END)
        self.daily_text.insert(tk.END, report)
    
    def generate_weekly_report(self):
        """Generate weekly report"""
        start_date = self.week_start.get()
        # Calculate end date (7 days later)
        from datetime import datetime, timedelta
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = start + timedelta(days=6)
        end_date = end.strftime("%Y-%m-%d")
        
        summary = self.db_manager.get_sales_summary(start_date, end_date)
        
        report = f"WEEKLY SALES REPORT\n"
        report += f"{start_date} to {end_date}\n"
        report += "=" * 50 + "\n\n"
        
        if summary and summary[0]:
            report += f"Total Orders: {summary[0]}\n"
            report += f"Total Revenue: ₹{summary[1]:.2f}\n"
            report += f"Total GST: ₹{summary[2]:.2f}\n"
            report += f"Average Order Value: ₹{summary[3]:.2f}\n\n"
            report += f"Payment Breakdown:\n"
            report += f"  Cash: ₹{summary[4]:.2f}\n"
            report += f"  Card: ₹{summary[5]:.2f}\n"
            report += f"  UPI: ₹{summary[6]:.2f}\n"
        else:
            report += "No data available for this period.\n"
        
        self.weekly_text.delete(1.0, tk.END)
        self.weekly_text.insert(tk.END, report)
    
    def generate_monthly_report(self):
        """Generate monthly report"""
        month = self.month_var.get()
        start_date = f"{month}-01"
        
        # Calculate last day of month
        from calendar import monthrange
        year, month_num = map(int, month.split('-'))
        last_day = monthrange(year, month_num)[1]
        end_date = f"{month}-{last_day:02d}"
        
        summary = self.db_manager.get_sales_summary(start_date, end_date)
        popular_items = self.db_manager.get_popular_items(30)
        
        report = f"MONTHLY SALES REPORT - {month}\n"
        report += "=" * 50 + "\n\n"
        
        if summary and summary[0]:
            report += f"Summary:\n"
            report += f"Total Orders: {summary[0]}\n"
            report += f"Total Revenue: ₹{summary[1]:.2f}\n"
            report += f"Total GST: ₹{summary[2]:.2f}\n"
            report += f"Average Order Value: ₹{summary[3]:.2f}\n\n"
            
            report += f"Payment Breakdown:\n"
            report += f"  Cash: ₹{summary[4]:.2f} ({summary[4]/summary[1]*100:.1f}%)\n"
            report += f"  Card: ₹{summary[5]:.2f} ({summary[5]/summary[1]*100:.1f}%)\n"
            report += f"  UPI: ₹{summary[6]:.2f} ({summary[6]/summary[1]*100:.1f}%)\n\n"
            
            report += "Top 5 Items:\n"
            report += "-" * 20 + "\n"
            for i, item in enumerate(popular_items[:5], 1):
                report += f"{i}. {item[0]} - Qty: {item[1]}, Sales: ₹{item[2]:.2f}\n"
        else:
            report += "No data available for this period.\n"
        
        self.monthly_text.delete(1.0, tk.END)
        self.monthly_text.insert(tk.END, report)
    
    def generate_custom_report(self):
        """Generate custom date range report"""
        start_date = self.custom_start.get()
        end_date = self.custom_end.get()
        
        summary = self.db_manager.get_sales_summary(start_date, end_date)
        
        report = f"CUSTOM SALES REPORT\n"
        report += f"{start_date} to {end_date}\n"
        report += "=" * 50 + "\n\n"
        
        if summary and summary[0]:
            days = (datetime.strptime(end_date, "%Y-%m-%d") - 
                   datetime.strptime(start_date, "%Y-%m-%d")).days + 1
            
            report += f"Period: {days} days\n"
            report += f"Total Orders: {summary[0]}\n"
            report += f"Total Revenue: ₹{summary[1]:.2f}\n"
            report += f"Total GST: ₹{summary[2]:.2f}\n"
            report += f"Average Order Value: ₹{summary[3]:.2f}\n"
            report += f"Average Daily Revenue: ₹{summary[1]/days:.2f}\n\n"
            
            report += f"Payment Breakdown:\n"
            report += f"  Cash: ₹{summary[4]:.2f}\n"
            report += f"  Card: ₹{summary[5]:.2f}\n"
            report += f"  UPI: ₹{summary[6]:.2f}\n"
        else:
            report += "No data available for this period.\n"
        
        self.custom_text.delete(1.0, tk.END)
        self.custom_text.insert(tk.END, report)