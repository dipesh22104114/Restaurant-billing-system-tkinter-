# app.py - Main Application Entry Point
import tkinter as tk
import os
import sys

# Add project directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'ui'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from ui.main_ui import RestaurantBillingGUI
from utils.db_utils import DatabaseManager

def main():
    """Main application entry point"""
    # Initialize database
    db_manager = DatabaseManager()
    db_manager.initialize_database()
    
    # Create main window
    root = tk.Tk()
    app = RestaurantBillingGUI(root, db_manager)
    
    # Center window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    # Start application
    root.mainloop()

if __name__ == "__main__":
    main()