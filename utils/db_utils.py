# utils/db_utils.py - Database Management Utilities
import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path='db/restaurant.db'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        
    def initialize_database(self):
        """Initialize SQLite database with required tables"""
        # Create db directory if it doesn't exist
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        self.create_tables()
        self.populate_sample_menu()
        
    def create_tables(self):
        """Create all required database tables"""
        # Menu table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                gst REAL DEFAULT 5.0,
                available BOOLEAN DEFAULT 1
            )
        ''')
        
        # Orders table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_date TEXT NOT NULL,
                order_time TEXT NOT NULL,
                order_type TEXT NOT NULL,
                subtotal REAL NOT NULL,
                gst_amount REAL NOT NULL,
                discount REAL DEFAULT 0,
                total_amount REAL NOT NULL,
                payment_method TEXT NOT NULL,
                status TEXT DEFAULT 'completed'
            )
        ''')
        
        # Order items table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                gst_rate REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders (id)
            )
        ''')
        
        # Daily sales summary table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_sales (
                date TEXT PRIMARY KEY,
                total_orders INTEGER DEFAULT 0,
                total_revenue REAL DEFAULT 0,
                total_gst REAL DEFAULT 0,
                cash_sales REAL DEFAULT 0,
                card_sales REAL DEFAULT 0,
                upi_sales REAL DEFAULT 0
            )
        ''')
        
        self.conn.commit()
    
    def populate_sample_menu(self):
        """Add sample menu items if menu is empty"""
        self.cursor.execute("SELECT COUNT(*) FROM menu")
        if self.cursor.fetchone()[0] == 0:
            sample_menu = [
                ('Margherita Pizza', 'Main Course', 299.00, 5.0),
                ('Chicken Burger', 'Main Course', 249.00, 5.0),
                ('Veg Burger', 'Main Course', 199.00, 5.0),
                ('Caesar Salad', 'Appetizer', 179.00, 5.0),
                ('Pasta Alfredo', 'Main Course', 329.00, 5.0),
                ('Chicken Pasta', 'Main Course', 379.00, 5.0),
                ('Garlic Bread', 'Appetizer', 129.00, 5.0),
                ('French Fries', 'Appetizer', 99.00, 5.0),
                ('Chocolate Cake', 'Dessert', 149.00, 5.0),
                ('Ice Cream', 'Dessert', 89.00, 5.0),
                ('Fresh Lime Soda', 'Beverage', 79.00, 12.0),
                ('Coca Cola', 'Beverage', 69.00, 12.0),
                ('Coffee', 'Beverage', 99.00, 12.0),
                ('Tea', 'Beverage', 59.00, 12.0),
                ('Paneer Tikka', 'Appetizer', 239.00, 5.0),
                ('Chicken Tikka', 'Appetizer', 279.00, 5.0),
                ('Veg Biryani', 'Main Course', 299.00, 5.0),
                ('Chicken Biryani', 'Main Course', 349.00, 5.0),
                ('Dal Tadka', 'Main Course', 189.00, 5.0),
                ('Naan', 'Main Course', 49.00, 5.0)
            ]
            
            try:
                self.cursor.executemany(
                    "INSERT INTO menu (name, category, price, gst) VALUES (?, ?, ?, ?)",
                    sample_menu
                )
                self.conn.commit()
                print("Sample menu populated successfully!")
            except sqlite3.IntegrityError:
                print("Menu items already exist.")
    
    def get_menu_items(self, category=None):
        """Get all menu items or items from specific category"""
        if category:
            self.cursor.execute("SELECT * FROM menu WHERE category = ? AND available = 1", (category,))
        else:
            self.cursor.execute("SELECT * FROM menu WHERE available = 1")
        return self.cursor.fetchall()
    
    def get_categories(self):
        """Get all unique categories"""
        self.cursor.execute("SELECT DISTINCT category FROM menu WHERE available = 1")
        return [row[0] for row in self.cursor.fetchall()]
    
    def add_menu_item(self, name, category, price, gst=5.0):
        """Add new menu item"""
        try:
            self.cursor.execute(
                "INSERT INTO menu (name, category, price, gst) VALUES (?, ?, ?, ?)",
                (name, category, price, gst)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def save_order(self, order_data, order_items):
        """Save order and order items to database"""
        try:
            # Insert order
            self.cursor.execute('''
                INSERT INTO orders (order_date, order_time, order_type, subtotal, 
                                  gst_amount, discount, total_amount, payment_method)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', order_data)
            
            order_id = self.cursor.lastrowid
            
            # Insert order items
            for item in order_items:
                self.cursor.execute('''
                    INSERT INTO order_items (order_id, item_name, quantity, 
                                           unit_price, total_price, gst_rate)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (order_id, item['name'], item['quantity'], 
                     item['price'], item['total'], item['gst_rate']))
            
            # Update daily sales
            self.update_daily_sales(order_data)
            
            self.conn.commit()
            return order_id
            
        except Exception as e:
            self.conn.rollback()
            print(f"Error saving order: {e}")
            return None
    
    def update_daily_sales(self, order_data):
        """Update daily sales summary"""
        date = order_data[0]  # order_date
        total_amount = order_data[6]  # total_amount
        payment_method = order_data[7]  # payment_method
        
        # Check if entry exists for today
        self.cursor.execute("SELECT * FROM daily_sales WHERE date = ?", (date,))
        existing = self.cursor.fetchone()
        
        if existing:
            # Update existing record
            payment_field = f"{payment_method.lower()}_sales"
            self.cursor.execute(f'''
                UPDATE daily_sales 
                SET total_orders = total_orders + 1,
                    total_revenue = total_revenue + ?,
                    total_gst = total_gst + ?,
                    {payment_field} = {payment_field} + ?
                WHERE date = ?
            ''', (total_amount, order_data[5], total_amount, date))
        else:
            # Create new record
            payment_amounts = {'cash_sales': 0, 'card_sales': 0, 'upi_sales': 0}
            payment_amounts[f"{payment_method.lower()}_sales"] = total_amount
            
            self.cursor.execute('''
                INSERT INTO daily_sales (date, total_orders, total_revenue, total_gst,
                                       cash_sales, card_sales, upi_sales)
                VALUES (?, 1, ?, ?, ?, ?, ?)
            ''', (date, total_amount, order_data[5], 
                 payment_amounts['cash_sales'], 
                 payment_amounts['card_sales'], 
                 payment_amounts['upi_sales']))
    
    def get_daily_sales(self, date=None):
        """Get daily sales data"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        self.cursor.execute("SELECT * FROM daily_sales WHERE date = ?", (date,))
        return self.cursor.fetchone()
    
    def get_orders_by_date(self, date=None):
        """Get all orders for a specific date"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        self.cursor.execute('''
            SELECT * FROM orders 
            WHERE order_date = ? 
            ORDER BY order_time DESC
        ''', (date,))
        return self.cursor.fetchall()
    
    def get_popular_items(self, days=30):
        """Get most popular items in last N days"""
        self.cursor.execute('''
            SELECT oi.item_name, 
                   SUM(oi.quantity) as total_quantity,
                   SUM(oi.total_price) as total_sales,
                   COUNT(DISTINCT oi.order_id) as order_count
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE o.order_date >= date('now', '-{} days')
            GROUP BY oi.item_name
            ORDER BY total_quantity DESC
            LIMIT 10
        '''.format(days))
        return self.cursor.fetchall()
    
    def get_sales_summary(self, start_date, end_date):
        """Get sales summary for date range"""
        self.cursor.execute('''
            SELECT 
                COUNT(*) as total_orders,
                SUM(total_amount) as total_revenue,
                SUM(gst_amount) as total_gst,
                AVG(total_amount) as average_order,
                SUM(CASE WHEN payment_method = 'Cash' THEN total_amount ELSE 0 END) as cash_sales,
                SUM(CASE WHEN payment_method = 'Card' THEN total_amount ELSE 0 END) as card_sales,
                SUM(CASE WHEN payment_method = 'UPI' THEN total_amount ELSE 0 END) as upi_sales
            FROM orders
            WHERE order_date BETWEEN ? AND ?
        ''', (start_date, end_date))
        return self.cursor.fetchone()
    
    def export_orders_to_csv(self, filename, start_date=None, end_date=None):
        """Export orders to CSV file"""
        import csv
        
        query = '''
            SELECT o.id, o.order_date, o.order_time, o.order_type,
                   o.subtotal, o.gst_amount, o.discount, o.total_amount, 
                   o.payment_method, o.status
            FROM orders o
        '''
        
        params = []
        if start_date and end_date:
            query += " WHERE o.order_date BETWEEN ? AND ?"
            params = [start_date, end_date]
        
        query += " ORDER BY o.order_date DESC, o.order_time DESC"
        
        self.cursor.execute(query, params)
        orders = self.cursor.fetchall()
        
        with open(filename, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Order ID', 'Date', 'Time', 'Type', 'Subtotal', 
                           'GST', 'Discount', 'Total', 'Payment', 'Status'])
            writer.writerows(orders)
        
        return len(orders)
    
    def close_connection(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def __del__(self):
        """Destructor to ensure connection is closed"""
        self.close_connection()