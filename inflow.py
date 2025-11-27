import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import datetime, date, timedelta

# --- CONFIG ---
st.set_page_config(page_title="FinOps V7: SaaS Mode", page_icon="🦁", layout="wide")
DB_FILE = "finance.db"

# --- DATABASE ENGINE ---
def run_query(query, params=()):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute(query, params)
        if query.strip().upper().startswith("SELECT"):
            data = c.fetchall()
            cols = [description[0] for description in c.description]
            conn.close()
            return pd.DataFrame(data, columns=cols)
        else:
            conn.commit()
            conn.close()
    except Exception as e:
        conn.close()
        st.error(f"Database Error: {e}")
        return pd.DataFrame()

def init_db():
    # 1. Transactions
    run_query('''CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, amount REAL, category TEXT, description TEXT, type TEXT)''')
    # 2. Pending
    run_query('''CREATE TABLE IF NOT EXISTS pending (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            due_date TEXT, amount REAL, description TEXT, type TEXT, status TEXT)''')
    # 3. Forex
    run_query('''CREATE TABLE IF NOT EXISTS forex_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, equity_usd REAL, note TEXT)''')
    # 4. Subscriptions (NEW!)
    run_query('''CREATE TABLE IF NOT EXISTS subscriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT, service_name TEXT, amount REAL, next_due_date TEXT, status TEXT)''')

init_db()

# --- SIDEBAR NAV ---
st.sidebar.title("🦁 King's Ledger")
# Added "RDP / Subscriptions" to the list
app_mode = st.sidebar.radio("Navigate", ["📊 Dashboard", "🔄 RDP / Subscriptions", "📈 Forex Compounder", "⏳ Pending / Debts"])

# ==========================================
# PAGE 1: RDP / SUBSCRIPTIONS (NEW!)
# ==========================================
if app_mode == "🔄 RDP / Subscriptions":
    st.title("🔄 Recurring Clients Manager")
    
    # 1. ADD NEW CLIENT FORM
    with st.expander("➕ Add New Client", expanded=False):
        with st.form("sub_form"):
            c1, c2, c3, c4 = st.columns(4)
            s_name = c1.text_input("Client Name")
            s_service = c2.text_input("Service (e.g. 4GB RDP)")
            s_amount = c3.number_input("Monthly Price (₦)", min_value=0, step=1000)
            s_date = c4.date_input("First Due Date", date.today())
            
            if st.form_submit_button("Add Client"):
                run_query("INSERT INTO subscriptions (client_name, service_name, amount, next_due_date, status) VALUES (?, ?, ?, ?, 'Active')", 
                          (s_name, s_service, s_amount, s_date))
                st.success(f"Added {s_name}!")
                st.rerun()

    # 2. CLIENT LIST
    df_subs = run_query("SELECT * FROM subscriptions")
    
    if not df_subs.empty:
        st.write("---")
        
        # Calculate Monthly Recurring Revenue (MRR)
        total_mrr = df_subs['amount'].sum()
        st.metric("Total Monthly Revenue (MRR)", f"₦{total_mrr:,.0f}", f"{len(df_subs)} Active Clients")
        
        st.subheader("Client List")
        
        # Header Row
        h1, h2, h3, h4, h5 = st.columns([2, 2, 2, 2, 2])
        h1.markdown("**Client**")
        h2.markdown("**Service**")
        h3.markdown("**Next Due**")
        h4.markdown("**Status**")
        h5.markdown("**Action**")
        st.divider()

        for index, row in df_subs.iterrows():
            c1, c2, c3, c4, c5 = st.columns([2, 2, 2, 2, 2])
            
            # Date Logic
            due_date_obj = datetime.strptime(row['next_due_date'], '%Y-%m-%d').date()
            days_left = (due_date_obj - date.today()).days
            
            # Visuals
            c1.write(f"**{row['client_name']}**")
            c2.caption(f"{row['service_name']} (₦{row['amount']:,.0f})")
            c3.write(due_date_obj.strftime('%Y-%m-%d'))
            
            # Status Logic
            if days_left < 0:
                c4.error(f"OVERDUE ({abs(days_left)} days)")
            elif days_left <= 3:
                c4.warning(f"Due soon ({days_left} days)")
            else:
                c4.success(f"Active ({days_left} days left)")

            # BUTTONS
            # RENEW BUTTON: Updates date + Adds to Income
            if c5.button("✅ Renew 1 Mo.", key=f"ren_{row['id']}"):
                # 1. Calculate new date
                new_date = due_date_obj + timedelta(days=30)
                # 2. Update Subscription Table
                run_query("UPDATE subscriptions SET next_due_date=? WHERE id=?", (new_date, row['id']))
                # 3. Log into Main Cashflow
                run_query("INSERT INTO transactions (date, amount, category, description, type) VALUES (?, ?, ?, ?, 'Income')", 
                          (date.today(), row['amount'], 'RDP Sales', f"Renewal: {row['client_name']}", 'Income'))
                st.toast(f"Renewed {row['client_name']} & Logged Income!")
                st.rerun()
            
            # DELETE BUTTON (Small X)
            if c5.button("❌", key=f"del_sub_{row['id']}"):
                run_query("DELETE FROM subscriptions WHERE id=?", (row['id'],))
                st.rerun()
    else:
        st.info("No clients yet. Add your first one above!")


# ==========================================
# PAGE 2: DASHBOARD (Standard)
# ==========================================
elif app_mode == "📊 Dashboard":
    # Sidebar Logging (Fixed Dropdowns)
    st.sidebar.divider()
    st.sidebar.subheader("📝 Log Cashflow")
    tx_type = st.sidebar.radio("Flow Type", ["Income", "Expense"], horizontal=True)
    
    if tx_type == "Income":
        cats = ["RDP Sales", "Web Dev Gig", "Salary", "Forex Profit", "Other"]
    else:
        cats = ["Data/Internet", "Forex Capital (Deposit)", "Japa Fund", "Food/Outing", "Clothes/Drip", "Biz Reinvestment", "Server Costs", "Debt Repayment", "Transport", "Other"]

    with st.sidebar.form("cash_form", clear_on_submit=True):
        tx_date = st.date_input("Date", date.today())
        tx_cat = st.selectbox("Category", cats)
        tx_amount = st.number_input("Amount (₦)", min_value=0, step=1000)
        tx_desc = st.text_input("Note")
        if st.form_submit_button("💾 Save Cashflow"):
            run_query("INSERT INTO transactions (date, amount, category, description, type) VALUES (?, ?, ?, ?, ?)", (tx_date, tx_amount, tx_cat, tx_desc, tx_type))
            st.success("Saved!")
            st.rerun()

    # Main Dashboard UI
    current_month_val = datetime.now().strftime("%Y-%m")
    view_month = st.sidebar.text_input("Filter Month (YYYY-MM)", value=current_month_val)

    df_all = run_query("SELECT * FROM transactions")
    if df_all.empty:
        st.info("Log your first transaction sidebar.")
        st.stop()

    df_all['date'] = pd.to_datetime(df_all['date'])
    df_all['month_str'] = df_all['date'].dt.strftime('%Y-%m')
    df_month = df_all[df_all['month_str'] == view_month]

    st.title(f"📊 Dashboard: {view_month}")
    
    inc = df_month[df_month['type'] == "Income"]['amount'].sum()
    exp = df_month[df_month['type'] == "Expense"]['amount'].sum()
    net = inc - exp
    japa_saved = df_all[df_all['category'] == "Japa Fund"]['amount'].sum()
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Inflow", f"₦{inc:,.0f}")
    m2.metric("Outflow", f"₦{exp:,.0f}")
    m3.metric("Net Profit", f"₦{net:,.0f}", delta_color="normal" if net > 0 else "inverse")
    m4.metric("🇺🇸 Japa Fund", f"${japa_saved/1500:,.0f} USD", f"₦{japa_saved:,.0f}")

    g1, g2 = st.columns([2, 1])
    with g1:
        df_chart = df_all.groupby(['month_str', 'type'])['amount'].sum().reset_index()
        fig = px.bar(df_chart, x="month_str", y="amount", color="type", barmode="group", color_discrete_map={"Income": "#00CC96", "Expense": "#EF553B"}, title="Cashflow Trend")
        st.plotly_chart(fig, use_container_width=True)
    with g2:
        st.subheader("Spend Split")
        if not df_month.empty:
            df_exp = df_month[df_month['type'] == "Expense"]
            if not df_exp.empty:
                fig_pie = px.pie(df_exp, values='amount', names='category', hole=0.4)
                st.plotly_chart(fig_pie, use_container_width=True)

    # JAPA & DRIP
    st.write("---")
    c_japa, c_drip = st.columns(2)
    with c_japa:
        st.subheader("✈️ Japa Progress")
        japa_target = 5000000
        st.progress(min(japa_saved / japa_target, 1.0))
        st.write(f"**₦{japa_saved:,.0f}** saved of **₦{japa_target:,.0f}**")
    with c_drip:
        st.subheader("👟 Drip Target")
        col_img, col_stat = st.columns([1, 2])
        col_img.image("https://images.unsplash.com/photo-1542291026-7eec264c27ff", width=100)
        saved_clothes = df_all[df_all['category'] == "Clothes/Drip"]['amount'].sum()
        target_clothes = 85000
        col_stat.write(f"**₦{saved_clothes:,.0f}** / ₦{target_clothes:,.0f}")
        col_stat.progress(min(saved_clothes/target_clothes, 1.0))

    # HISTORY
    st.write("---")
    st.subheader("📜 Recent Log")
    if not df_month.empty:
        for index, row in df_month.sort_values(by='id', ascending=False).iterrows():
            c1, c2, c3, c4, c5 = st.columns([2, 2, 3, 2, 1])
            amt_color = "green" if row['type'] == "Income" else "red"
            c1.write(row['date'].strftime('%Y-%m-%d'))
            c2.write(row['category'])
            c3.write(row['description'] if row['description'] else "-")
            c4.markdown(f":{amt_color}[₦{row['amount']:,.0f}]")
            if c5.button("❌", key=f"del_{row['id']}"):
                run_query("DELETE FROM transactions WHERE id=?", (row['id'],))
                st.rerun()

# ==========================================
# PAGE 3: FOREX
# ==========================================
elif app_mode == "📈 Forex Compounder":
    st.title("📈 Forex Growth")
    with st.sidebar.form("forex_form"):
        st.subheader("Log Equity")
        f_date = st.date_input("Date", date.today())
        f_equity = st.number_input("Balance ($)", min_value=0.0, step=0.1)
        f_note = st.text_input("Note")
        f_submit = st.form_submit_button("Plot Point") # FIXED
        if f_submit:
            run_query("INSERT INTO forex_log (date, equity_usd, note) VALUES (?, ?, ?)", (f_date, f_equity, f_note))
            st.rerun()

    df_forex = run_query("SELECT * FROM forex_log ORDER BY date ASC")
    if not df_forex.empty:
        latest = df_forex.iloc[-1]['equity_usd']
        start = df_forex.iloc[0]['equity_usd']
        c1, c2 = st.columns(2)
        c1.metric("Equity", f"${latest:,.2f}")
        c2.metric("Growth", f"{((latest-start)/start*100):.1f}%")
        fig_fx = px.line(df_forex, x='date', y='equity_usd', markers=True, template="plotly_dark")
        fig_fx.update_traces(line_color='#00CC96', line_width=3)
        st.plotly_chart(fig_fx, use_container_width=True)

# ==========================================
# PAGE 4: PENDING / DEBTS
# ==========================================
elif app_mode == "⏳ Pending / Debts":
    st.title("⏳ Debts Manager")
    with st.expander("➕ Add Item", expanded=True):
        c1, c2, c3 = st.columns(3)
        p_desc = c1.text_input("Desc")
        p_amount = c2.number_input("Amt", step=1000)
        p_type = c3.selectbox("Type", ["I Owe (Debt)", "Expecting (Receivable)"])
        if st.button("Add"):
            run_query("INSERT INTO pending (due_date, amount, description, type, status) VALUES (?, ?, ?, ?, 'Pending')", (date.today(), p_amount, p_desc, p_type))
            st.rerun()
            
    df_pending = run_query("SELECT * FROM pending WHERE status='Pending'")
    if not df_pending.empty:
        col_owe, col_rec = st.columns(2)
        with col_owe:
            st.subheader("🔴 Debts")
            for i, r in df_pending[df_pending['type']=="I Owe (Debt)"].iterrows():
                st.error(f"{r['description']}: ₦{r['amount']:,.0f}")
                if st.button("Paid", key=f"p{r['id']}"):
                    run_query("UPDATE pending SET status='Cleared' WHERE id=?", (r['id'],))
                    run_query("INSERT INTO transactions (date, amount, category, description, type) VALUES (?, ?, 'Debt Repayment', ?, 'Expense')", (date.today(), r['amount'], f"Settled: {r['description']}"))
                    st.rerun()
        with col_rec:
            st.subheader("🟢 Receivables")
            for i, r in df_pending[df_pending['type']=="Expecting (Receivable)"].iterrows():
                st.success(f"{r['description']}: ₦{r['amount']:,.0f}")
                if st.button("Got it", key=f"r{r['id']}"):
                    run_query("UPDATE pending SET status='Cleared' WHERE id=?", (r['id'],))
                    run_query("INSERT INTO transactions (date, amount, category, description, type) VALUES (?, ?, 'Other', ?, 'Income')", (date.today(), r['amount'], f"Received: {r['description']}"))
                    st.rerun()