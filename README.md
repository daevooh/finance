# 🦁 King's Ledger (FinOps Dashboard)

A specialized financial command center built for Tech Freelancers, SaaS Founders, and Forex Traders.

This is not just a budget tracker; it is a **Business Operating System**. It handles recurring client subscriptions (RDP/SaaS), tracks Forex equity compounding, and visualizes "Japa" (Emigration) savings goals in real-time.

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.51-red)
![Plotly](https://img.shields.io/badge/Plotly-Data%20Viz-green)
![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey)

## 🚀 Key Features

### 1. 🔄 SaaS / RDP Client Manager (CRM)
- **Recurring Revenue Tracking:** detailed list of active clients.
- **Auto-Status:** Visual indicators for **Active** (Green), **Due Soon** (Yellow), and **Overdue** (Red) clients.
- **One-Click Renewal:** A "Renew" button that automatically pushes the due date by 30 days and logs the payment as "Income" in the main ledger.

### 2. 📈 Forex Compounder
- **Equity Curve:** Tracks the growth of trading capital over time (distinct from daily cashflow).
- **Visualization:** Plots a spline curve to visualize compounding progress week-over-week.

### 3. 📊 Cashflow Command Center
- **Monthly Filters:** Isolate performance by specific months (e.g., `2025-11`).
- **Inflow vs. Outflow:** Grouped bar charts to visualize burn rate vs. profit.
- **Spending Split:** Pie charts breaking down expenses (Data, Server Costs, Lifestyle).

### 4. 🎯 "Japa" & Lifestyle Goals
- **Japa Meter:** Tracks USD savings against a target (e.g., $5,000).
- **Drip Watchlist:** Visual progress bar for lifestyle purchases (Clothes/Gadgets) to enforce disciplined saving.

### 5. ⏳ Debt & Receivables
- **Pending List:** Track money owed to you and debts you owe.
- **Settlement Logic:** "Settle" buttons move items from the pending list to the actual financial ledger instantly.

---

## 🛠️ Tech Stack

- **Frontend/Backend:** Python (Streamlit)
- **Database:** SQLite (Auto-generated local file)
- **Visualization:** Plotly Express
- **Data Handling:** Pandas

---

## 💻 Installation & Setup

1. **Clone the Repo**
   ```bash
   git clone [https://github.com/your-username/kings-ledger.git](https://github.com/your-username/kings-ledger.git)
   cd kings-ledger
   # Windows
python -m venv budenv
.\budenv\Scripts\activate
2. **Create Virtual Environment**
# Mac/Linux
python3 -m venv budenv
source budenv/bin/activate
3. **Install requirements**
pip install -r requirements.txt
4. **Run the app**
streamlit run finance/finance_app.py
5. **Access the Dashboard**
Access the Dashboard Open your browser to http://localhost:8501. (Note: The database finance.db will be created automatically upon the first run).