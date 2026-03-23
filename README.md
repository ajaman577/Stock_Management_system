📦 Stock Master v1.0
Professional Inventory Management System
Developed to manage smale scale and large scale businesses in Uganda

🚀 Overview
Stock Master is a high-end, modular desktop application designed to streamline inventory tracking for local businesses. It features a modern "Midnight" UI, secure role-based authentication, real-time analytics, and automated Excel reporting.

🛠️ Tech Stack
Language: Python 3.10+

GUI: CustomTkinter (Modern UI Framework)

Database: SQLite3 (Local SQL Persistence)

Data Processing: Pandas (Analytics & Stock Logic)

Reporting: OpenPyXL (Excel Interoperability)

📂 Project Structure
Plaintext
stock_system/
├── main.py                 # Application Entry Point
├── database/               # SQL Storage & Manager
├── modules/                # Core Business Logic (Auth, Inventory, Reports)
├── ui/                     # Modular Interface Screens
└── requirements.txt        # System Dependencies
⚙️ Installation & Setup (Windows)
Clone/Extract Project:
Open your folder in the terminal/PowerShell.

Create Virtual Environment:

PowerShell
python -m venv venv
Activate Environment:

PowerShell
.\venv\Scripts\Activate.ps1
Install Dependencies:

PowerShell
pip install -r requirements.txt
🚦 How to Run
Ensure your venv is active.

Launch the application:

PowerShell
python main.py
Default Credentials: * Username: admin

Password: admin123

✨ Key Features for Evaluators
Modular Architecture: Clean separation of UI and Logic (MVC-lite).

Data Integrity: Foreign key relationships between products and transactions.

Low Stock Alerts: Automated threshold monitoring to prevent stock-outs.

Professional Export: Instant "One-Click" Excel report generation on the Desktop.