Restaurant Billing Software System
A complete, professional Restaurant Billing System built with Python, SQLite, and a modular architecture for ease of maintenance.
This application includes order management, billing calculation, database storage, PDF bill generation, and sales reporting.

📂 Folder Structure

RESTRO/
│
├── data/                      # Optional sample data directory
│
├── db/
│   └── restaurant.db           # SQLite database file
│
├── ui/                         # User Interface Components
│   ├── __init__.py
│   └── main_ui.py               # Main GUI interface
│
├── utils/                      # Utility Modules
│   ├── __init__.py
│   ├── calculator.py            # Billing calculations (GST, discount, totals)
│   └── db_utils.py              # Database operations and queries
│
├── app.py                       # Main application entry point
├── setup.py                     # Setup and installation script
└── README.md                    # Documentation

📌 Features

Core Functionality
1.Menu Management – Add, update, and view restaurant menu items with categories and GST rates.

2.Order Processing – Add/remove items, manage dine-in/takeaway orders.

3.GST & Discounts – Automatic tax calculation and discount handling.

4.Multiple Payment Methods – Cash, Card, and UPI supported.

5.PDF Bill Generation – Professional receipt format.

6.Database Storage – SQLite database for all transactions.

7.Sales Reports – Daily reports, popular items, and total revenue.

8.Data Export – Export sales data to CSV/JSON.

🛠 Modules Overview
1. app.py
Launches the system and GUI

Initializes database

Manages application flow

2. utils/db_utils.py
Handles database creation, queries, and updates

Stores orders and menu details

Generates sales reports

3. utils/calculator.py
BillingCalculator class

Computes totals with GST

Applies discounts

Validates bill data

4. ui/main_ui.py
Main Tkinter GUI

Displays menu

Manages orders

Generates PDF bills

Displays reports

5. setup.py
Checks dependencies

Creates required folders

Ensures correct Python version

🚀 Installation & Setup
1️⃣ Clone the Repository

git clone https://github.com/dipesh22104114/Restaurant-billing-system-tkinter-
cd restaurant-billing-software

2️⃣ Run Setup

python setup.py

3️⃣ Start the Application

python app.py


✅ Test Scenarios checked 
Multiple items with various quantities

GST-only billing

GST + Discount billing

Different payment modes

Empty order validation

Sales report generation

📄 License
This project is open-source and available under the MIT License.