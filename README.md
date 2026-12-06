# 🏪 Premanand Shop Management System

A Python-based Shop Management System built using **Streamlit and SQLite** to simplify daily shop operations, inventory management, billing, sales tracking, and expense management.

## 📌 Project Overview

Premanand Shop Management System is designed for small retail businesses, especially Namkin and Sweet Shops.

The application provides a simple dashboard to manage products, track stock, generate bills, monitor sales, record expenses, and get business insights through a free rule-based Business Assistant.

## 🚀 Features

### 1. Dashboard
- Total Products
- Total Bills
- Total Sales
- Available Stock

### 2. Billing Management
- Create customer bills
- Add products to cart
- Calculate bill amount

### 3. Product Management
- Manage shop products
- View product information

### 4. Inventory Management
- Add new stock
- Track available stock
- Monitor product quantities

### 5. Sales Reports
- View sales information
- Track total sales

### 6. Expense Management
- Record business expenses
- View total expenses

### 7. Free Business Assistant
- Ask questions about sales
- Check current stock
- View expense information
- Identify low-stock products
- Get database-based business insights

**Note:** The Business Assistant uses rule-based Python logic. It does not require a paid AI API.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Streamlit | Web Application Interface |
| SQLite | Database Management |
| Git | Version Control |
| GitHub | Source Code Management |

## 📂 Project Structure

```text
Premanand-Shop-Management/
│
├── app.py
├── assistant.py
├── database.py
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.x
- Git
- VS Code

### Step 1: Clone Repository

```bash
git clone https://github.com/ashish12148/Premanand-Shop-Management.git
```

### Step 2: Open Project Folder

```bash
cd Premanand-Shop-Management
```

### Step 3: Create Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment

For Windows Git Bash:

```bash
source venv/Scripts/activate
```

### Step 5: Install Streamlit

```bash
pip install streamlit
```

### Step 6: Run Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🗄️ Database

This project uses SQLite for storing shop-related information.

The database is created locally by the application. The actual database file is excluded from GitHub to avoid publishing local business records.

## 🔮 Future Enhancements

- Docker Containerization
- Jenkins CI/CD Pipeline
- SonarQube Code Quality Analysis
- Trivy Security Scanning
- AWS Cloud Deployment
- Nginx Reverse Proxy
- Prometheus and Grafana Monitoring
- PDF Bill Generation
- Advanced Sales and Profit Analytics
- Improved Hindi and English Business Assistant

## 👨‍💻 Developer
