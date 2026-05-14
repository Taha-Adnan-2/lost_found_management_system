"""
Smart Campus Lost & Found Management System
Streamlit Frontend — SQL Server (pyodbc)

Install dependencies:
    pip install streamlit pyodbc pandas plotly

Run:
    streamlit run lost_found_app.py
"""

import streamlit as st
import pyodbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, datetime

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Campus Lost & Found",
    page_icon="🎒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Sidebar */
    [data-testid="stSidebar"] { background: #1a1a2e; }
    [data-testid="stSidebar"] * { color: #e0e0e0 !important; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: #f0f4ff;
        border-left: 4px solid #4f6ef7;
        border-radius: 8px;
        padding: 12px 16px;
    }

    /* Section headers */
    .section-header {
        font-size: 1.4rem;
        font-weight: 700;
        color: #1a1a2e;
        border-bottom: 2px solid #4f6ef7;
        padding-bottom: 6px;
        margin-bottom: 16px;
    }

    /* Status badges */
    .badge-unclaimed    { background:#fff3cd; color:#856404;  padding:2px 10px; border-radius:12px; font-size:.82rem; font-weight:600; }
    .badge-claimed      { background:#d1e7dd; color:#0f5132;  padding:2px 10px; border-radius:12px; font-size:.82rem; font-weight:600; }
    .badge-review       { background:#cfe2ff; color:#084298;  padding:2px 10px; border-radius:12px; font-size:.82rem; font-weight:600; }
    .badge-disposed     { background:#f8d7da; color:#842029;  padding:2px 10px; border-radius:12px; font-size:.82rem; font-weight:600; }

    /* Table override */
    .dataframe thead th { background:#1a1a2e !important; color:white !important; }
    .stDataFrame { border-radius: 8px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATABASE CONNECTION
# ─────────────────────────────────────────────
@st.cache_resource(show_spinner="Connecting to SQL Server…")
def get_connection():
    """
    Edit SERVER and DATABASE to match your SSMS setup.
    Uses Windows Authentication (Trusted_Connection=yes).
    For SQL login, replace with UID=...;PWD=...
    """
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=RAZOR-BLADE-18\\SQLEXPRESS;"          # ← change if needed, e.g. localhost\\SQLEXPRESS
        "DATABASE=lost_found_db;"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(conn_str, autocommit=False)


def run_query(sql: str, params=None) -> pd.DataFrame:
    conn = get_connection()
    return pd.read_sql(sql, conn, params=params)


def run_write(sql: str, params=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params or [])
    conn.commit()
    cursor.close()


# ─────────────────────────────────────────────
# HELPER UTILITIES
# ─────────────────────────────────────────────
STATUS_COLORS = {
    "Unclaimed":    "#ffc107",
    "Claimed":      "#198754",
    "Under Review": "#0d6efd",
    "Disposed":     "#dc3545",
}

CLAIM_COLORS = {
    "Pending":  "#ffc107",
    "Approved": "#198754",
    "Rejected": "#dc3545",
}


def fmt_status(s):
    colors = {**STATUS_COLORS, **CLAIM_COLORS}
    c = colors.get(s, "#6c757d")
    return f'<span style="background:{c}22;color:{c};padding:2px 10px;border-radius:12px;font-size:.82rem;font-weight:600">{s}</span>'


def section(title: str):
    st.markdown(f'<div class="section-header">📌 {title}</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎒 Lost & Found")
    st.markdown("**Smart Campus System**")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        [
            "📊 Dashboard",
            "📦 Items",
            "📋 Claim Requests",
            "🎓 Students",
            "👷 Staff",
            "🔔 Notifications",
            "📈 Analytics",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("SQL Server · SSMS · Streamlit")


# ═══════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ═══════════════════════════════════════════════════════════
if page == "📊 Dashboard":
    st.title("📊 Dashboard")

    # KPI metrics
    kpi_sql = """
        SELECT
            COUNT(*) AS total_items,
            SUM(CASE WHEN status='Unclaimed'    THEN 1 ELSE 0 END) AS unclaimed,
            SUM(CASE WHEN status='Under Review' THEN 1 ELSE 0 END) AS under_review,
            SUM(CASE WHEN status='Claimed'      THEN 1 ELSE 0 END) AS claimed,
            SUM(CASE WHEN status='Disposed'     THEN 1 ELSE 0 END) AS disposed
        FROM Item
    """
    kpi = run_query(kpi_sql).iloc[0]

    claim_kpi_sql = """
        SELECT
            COUNT(*) AS total_claims,
            SUM(CASE WHEN status='Pending'  THEN 1 ELSE 0 END) AS pending,
            SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END) AS approved,
            SUM(CASE WHEN status='Rejected' THEN 1 ELSE 0 END) AS rejected
        FROM ClaimRequest
    """
    ckpi = run_query(claim_kpi_sql).iloc[0]

    notif_sql = "SELECT COUNT(*) AS unread FROM Notification WHERE is_read=0"
    unread = run_query(notif_sql).iloc[0]["unread"]

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric("📦 Total Items",   int(kpi["total_items"]))
    col2.metric("🟡 Unclaimed",     int(kpi["unclaimed"]))
    col3.metric("🔵 Under Review",  int(kpi["under_review"]))
    col4.metric("🟢 Claimed",       int(kpi["claimed"]))
    col5.metric("📋 Pending Claims",int(ckpi["pending"]))
    col6.metric("🔔 Unread Notifs", int(unread))

    st.markdown("---")

    col_a, col_b = st.columns(2)

    # Item status pie
    with col_a:
        st.subheader("Item Status Distribution")
        pie_data = pd.DataFrame({
            "Status": ["Unclaimed", "Under Review", "Claimed", "Disposed"],
            "Count":  [kpi["unclaimed"], kpi["under_review"], kpi["claimed"], kpi["disposed"]],
        })
        fig = px.pie(
            pie_data, names="Status", values="Count",
            color="Status",
            color_discrete_map=STATUS_COLORS,
            hole=0.4,
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(showlegend=False, margin=dict(t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    # Items per category bar
    with col_b:
        st.subheader("Items by Category")
        cat_df = run_query("""
            SELECT c.name AS Category, COUNT(i.item_id) AS Count
            FROM Item i JOIN Category c ON i.category_id=c.category_id
            GROUP BY c.name ORDER BY Count DESC
        """)
        fig2 = px.bar(
            cat_df, x="Count", y="Category", orientation="h",
            color="Count", color_continuous_scale="Blues",
        )
        fig2.update_layout(
            coloraxis_showscale=False,
            yaxis=dict(autorange="reversed"),
            margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    col_c, col_d = st.columns(2)

    # Monthly trend
    with col_c:
        st.subheader("Monthly Items Reported")
        trend_df = run_query("""
            SELECT FORMAT(date_reported,'yyyy-MM') AS Month,
                   COUNT(*) AS Reported,
                   SUM(CASE WHEN status='Claimed' THEN 1 ELSE 0 END) AS Claimed
            FROM Item
            GROUP BY FORMAT(date_reported,'yyyy-MM')
            ORDER BY Month
        """)
        fig3 = px.line(
            trend_df, x="Month", y=["Reported", "Claimed"],
            markers=True,
            color_discrete_sequence=["#4f6ef7", "#198754"],
        )
        fig3.update_layout(margin=dict(t=10, b=10), legend_title="")
        st.plotly_chart(fig3, use_container_width=True)

    # Top locations
    with col_d:
        st.subheader("Top 5 Locations")
        loc_df = run_query("""
            SELECT TOP 5
                CONCAT(l.building,' — ',l.area_name) AS Location,
                COUNT(i.item_id) AS Items
            FROM Item i JOIN Location l ON i.location_id=l.location_id
            GROUP BY l.location_id, l.building, l.area_name
            ORDER BY Items DESC
        """)
        fig4 = px.bar(
            loc_df, x="Items", y="Location", orientation="h",
            color="Items", color_continuous_scale="Oranges",
        )
        fig4.update_layout(
            coloraxis_showscale=False,
            yaxis=dict(autorange="reversed"),
            margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig4, use_container_width=True)

    # Recent items table
    st.markdown("---")
    st.subheader("🕐 Recently Reported Items")
    recent = run_query("""
        SELECT TOP 8
            i.item_id AS ID, i.title AS Title, i.status AS Status,
            c.name AS Category,
            CONCAT(l.building,', ',l.area_name) AS Location,
            i.date_reported AS [Date Reported]
        FROM Item i
        JOIN Category c ON i.category_id=c.category_id
        JOIN Location l ON i.location_id=l.location_id
        ORDER BY i.date_reported DESC
    """)
    st.dataframe(recent, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════
# PAGE: ITEMS
# ═══════════════════════════════════════════════════════════
elif page == "📦 Items":
    st.title("📦 Items Management")

    tabs = st.tabs(["🔍 Browse & Search", "➕ Add New Item", "✏️ Update Status", "🗑️ Delete Item"])

    # ── Tab 1: Browse (with BETWEEN date range filter)
    with tabs[0]:
        section("Search & Filter Items")
        c1, c2, c3 = st.columns(3)
        keyword  = c1.text_input("🔎 Keyword (title / description)", "")
        status_f = c2.selectbox("Status", ["All", "Unclaimed", "Under Review", "Claimed", "Disposed"])
        cats     = run_query("SELECT name FROM Category ORDER BY name")["name"].tolist()
        cat_f    = c3.selectbox("Category", ["All"] + cats)

        use_date_range = st.checkbox("📅 Filter by Date Found range (BETWEEN)")
        d1, d2 = st.columns(2)
        date_from = d1.date_input("From", value=date(2025, 1, 1), disabled=not use_date_range)
        date_to   = d2.date_input("To",   value=date.today(),     disabled=not use_date_range)

        sql = """
            SELECT
                i.item_id AS ID,
                i.title AS Title,
                i.status AS Status,
                c.name AS Category,
                CONCAT(l.building,', ',l.area_name) AS Location,
                s.name AS [Found By],
                i.date_found AS [Date Found],
                i.date_reported AS [Date Reported],
                i.description AS Description
            FROM Item i
            JOIN Category c ON i.category_id=c.category_id
            JOIN Location l ON i.location_id=l.location_id
            LEFT JOIN Staff s ON i.found_by_staff_id=s.staff_id
            WHERE 1=1
        """
        params = []
        if keyword:
            sql += " AND (i.title LIKE ? OR i.description LIKE ?)"
            params += [f"%{keyword}%", f"%{keyword}%"]
        if status_f != "All":
            sql += " AND i.status=?"
            params.append(status_f)
        if cat_f != "All":
            sql += " AND c.name=?"
            params.append(cat_f)
        if use_date_range:
            sql += " AND i.date_found BETWEEN ? AND ?"
            params += [date_from, date_to]
        sql += " ORDER BY i.date_reported DESC"

        df = run_query(sql, params)
        st.info(f"**{len(df)}** item(s) found")
        st.dataframe(df.drop(columns=["Description"]), use_container_width=True, hide_index=True)

        if not df.empty:
            with st.expander("📄 View full descriptions"):
                for _, row in df.iterrows():
                    st.markdown(f"**#{row['ID']} — {row['Title']}** *(Status: {row['Status']})*")
                    st.caption(row["Description"] or "No description")
                    st.divider()

    # ── Tab 2: Add New Item
    with tabs[1]:
        section("Report a New Found Item")
        with st.form("add_item_form"):
            a1, a2 = st.columns(2)
            title = a1.text_input("Item Title *")
            status = a2.selectbox("Initial Status", ["Unclaimed", "Under Review"])
            description = st.text_area("Description")

            b1, b2 = st.columns(2)
            date_found = b1.date_input("Date Found *", value=date.today())
            date_reported = b2.date_input("Date Reported *", value=date.today())

            cats_df = run_query("SELECT category_id, name FROM Category ORDER BY name")
            cat_map = dict(zip(cats_df["name"], cats_df["category_id"]))
            locs_df = run_query("SELECT location_id, CONCAT(building,' — ',area_name) AS loc FROM Location ORDER BY loc")
            loc_map = dict(zip(locs_df["loc"], locs_df["location_id"]))
            staff_df = run_query("SELECT staff_id, name FROM Staff ORDER BY name")
            staff_map = dict(zip(staff_df["name"], staff_df["staff_id"]))

            c1, c2, c3 = st.columns(3)
            sel_cat   = c1.selectbox("Category *",   list(cat_map.keys()))
            sel_loc   = c2.selectbox("Location *",   list(loc_map.keys()))
            sel_staff = c3.selectbox("Found By (Staff) *", list(staff_map.keys()))

            submitted = st.form_submit_button("✅ Add Item", type="primary")
            if submitted:
                if not title:
                    st.error("Title is required.")
                else:
                    run_write("""
                        INSERT INTO Item (title, description, date_found, date_reported, status,
                                         category_id, location_id, found_by_staff_id)
                        VALUES (?,?,?,?,?,?,?,?)
                    """, [title, description, date_found, date_reported, status,
                          cat_map[sel_cat], loc_map[sel_loc], staff_map[sel_staff]])
                    st.success(f"✅ Item **'{title}'** added successfully!")
                    st.cache_resource.clear()

    # ── Tab 3: Update Status
    with tabs[2]:
        section("Update Item Status")
        items_df = run_query("SELECT item_id, CONCAT('#',CAST(item_id AS VARCHAR),' — ',title) AS label FROM Item ORDER BY item_id DESC")
        item_map  = dict(zip(items_df["label"], items_df["item_id"]))
        sel_item  = st.selectbox("Select Item", list(item_map.keys()))
        new_status = st.selectbox("New Status", ["Unclaimed", "Under Review", "Claimed", "Disposed"])

        if st.button("🔄 Update Status", type="primary"):
            run_write("UPDATE Item SET status=? WHERE item_id=?",
                      [new_status, item_map[sel_item]])
            st.success(f"Status updated to **{new_status}**!")


    # ── Tab 4: Delete Item (safe DELETE with WHERE)
    with tabs[3]:
        section("Delete an Item")
        st.warning("⚠️ Only items with **no linked claim requests** can be deleted. This action is permanent.")

        deletable_df = run_query("""
            SELECT i.item_id,
                   CONCAT('#', CAST(i.item_id AS VARCHAR), ' -- ', i.title,
                          ' [', i.status, ']') AS label
            FROM Item i
            WHERE i.item_id NOT IN (SELECT DISTINCT item_id FROM ClaimRequest)
            ORDER BY i.item_id DESC
        """)

        if deletable_df.empty:
            st.info("No items available for deletion (all items have linked claim requests).")
        else:
            del_map     = dict(zip(deletable_df["label"], deletable_df["item_id"]))
            sel_del     = st.selectbox("Select Item to Delete", list(del_map.keys()))
            confirm_del = st.checkbox("I confirm I want to permanently delete this item")
            if st.button("Delete Item", type="primary", disabled=not confirm_del):
                run_write("""
                    DELETE FROM Item
                    WHERE item_id = ?
                      AND item_id NOT IN (SELECT DISTINCT item_id FROM ClaimRequest)
                """, [del_map[sel_del]])
                st.success("Item deleted successfully.")

        st.markdown("---")
        section("Delete Old Read Notifications (Bulk Cleanup)")
        st.caption("Removes read notifications older than the selected number of days.")
        days_old = st.slider("Delete notifications older than (days)", 30, 365, 90)

        notif_count = run_query("""
            SELECT COUNT(*) AS cnt FROM Notification
            WHERE is_read = 1 AND sent_at < DATEADD(DAY, ?, GETDATE())
        """, [-days_old]).iloc[0]["cnt"]

        st.info(f"**{int(notif_count)}** read notification(s) older than {days_old} days found.")
        confirm_notif = st.checkbox("I confirm deletion of these notifications")
        if st.button("Delete Old Notifications", disabled=not confirm_notif):
            run_write("""
                DELETE FROM Notification
                WHERE is_read = 1
                  AND sent_at < DATEADD(DAY, ?, GETDATE())
            """, [-days_old])
            st.success("Deleted old read notifications.")


# ═══════════════════════════════════════════════════════════
# PAGE: CLAIM REQUESTS
# ═══════════════════════════════════════════════════════════
elif page == "📋 Claim Requests":
    st.title("📋 Claim Requests")
    tabs = st.tabs(["📂 All Claims", "➕ New Claim", "✅ Resolve Claim"])

    with tabs[0]:
        section("Claim Requests Overview")
        status_f = st.selectbox("Filter by Status", ["All", "Pending", "Approved", "Rejected"])
        sql = """
            SELECT
                cr.claim_id AS [Claim ID],
                i.title     AS [Item],
                st.name     AS [Student],
                st.department AS [Department],
                cr.claim_date AS [Claim Date],
                cr.status   AS [Status],
                cr.ownership_description AS [Ownership Proof],
                sf.name     AS [Resolved By],
                cr.resolved_date AS [Resolved Date]
            FROM ClaimRequest cr
            JOIN Item    i  ON cr.item_id=i.item_id
            JOIN Student st ON cr.student_id=st.student_id
            LEFT JOIN Staff sf ON cr.resolved_by_staff_id=sf.staff_id
        """
        if status_f != "All":
            sql += f" WHERE cr.status='{status_f}'"
        sql += " ORDER BY cr.claim_date DESC"

        df = run_query(sql)
        st.info(f"**{len(df)}** claim(s) found")
        display_df = df.drop(columns=["Ownership Proof"])
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        if not df.empty:
            with st.expander("📄 View Ownership Descriptions"):
                for _, row in df.iterrows():
                    st.markdown(f"**Claim #{row['Claim ID']} — {row['Item']}** by *{row['Student']}* ({row['Status']})")
                    st.caption(row["Ownership Proof"] or "No description provided")
                    st.divider()

    with tabs[1]:
        section("Submit a New Claim Request")
        with st.form("new_claim_form"):
            students_df = run_query("SELECT student_id, CONCAT(name,' (',department,')') AS label FROM Student ORDER BY name")
            stu_map = dict(zip(students_df["label"], students_df["student_id"]))
            items_df = run_query("SELECT item_id, CONCAT('#',CAST(item_id AS VARCHAR),' — ',title) AS label FROM Item WHERE status IN ('Unclaimed','Under Review') ORDER BY item_id DESC")
            it_map = dict(zip(items_df["label"], items_df["item_id"]))

            sel_stu  = st.selectbox("Student *", list(stu_map.keys()))
            sel_item = st.selectbox("Item *",    list(it_map.keys()))
            ownership = st.text_area("Ownership Description (proof) *",
                                     placeholder="Describe identifying features, serial numbers, etc.")
            claim_date = st.date_input("Claim Date", value=date.today())

            sub = st.form_submit_button("📨 Submit Claim", type="primary")
            if sub:
                if not ownership.strip():
                    st.error("Please provide an ownership description.")
                else:
                    run_write("""
                        INSERT INTO ClaimRequest (item_id, student_id, claim_date, status, ownership_description)
                        VALUES (?,?,?,'Pending',?)
                    """, [it_map[sel_item], stu_map[sel_stu], claim_date, ownership])
                    st.success("✅ Claim submitted successfully!")

    with tabs[2]:
        section("Resolve a Pending Claim")
        pending_df = run_query("""
            SELECT cr.claim_id,
                   CONCAT('#',CAST(cr.claim_id AS VARCHAR),' — ',i.title,' by ',st.name) AS label
            FROM ClaimRequest cr
            JOIN Item i ON cr.item_id=i.item_id
            JOIN Student st ON cr.student_id=st.student_id
            WHERE cr.status='Pending'
            ORDER BY cr.claim_date
        """)
        if pending_df.empty:
            st.info("No pending claims at the moment. 🎉")
        else:
            claim_map = dict(zip(pending_df["label"], pending_df["claim_id"]))
            sel_claim = st.selectbox("Select Pending Claim", list(claim_map.keys()))
            decision = st.radio("Decision", ["Approved", "Rejected"], horizontal=True)
            staff_df = run_query("SELECT staff_id, name FROM Staff ORDER BY name")
            staff_map = dict(zip(staff_df["name"], staff_df["staff_id"]))
            sel_staff = st.selectbox("Resolved By (Staff)", list(staff_map.keys()))
            resolve_date = st.date_input("Resolution Date", value=date.today())

            if st.button("✅ Submit Resolution", type="primary"):
                run_write("""
                    UPDATE ClaimRequest
                    SET status=?, resolved_by_staff_id=?, resolved_date=?
                    WHERE claim_id=?
                """, [decision, staff_map[sel_staff], resolve_date, claim_map[sel_claim]])
                if decision == "Approved":
                    run_write("""
                        UPDATE Item SET status='Claimed'
                        WHERE item_id=(SELECT item_id FROM ClaimRequest WHERE claim_id=?)
                    """, [claim_map[sel_claim]])
                st.success(f"Claim **{decision}** and item status updated!")


# ═══════════════════════════════════════════════════════════
# PAGE: STUDENTS
# ═══════════════════════════════════════════════════════════
elif page == "🎓 Students":
    st.title("🎓 Students")
    tabs = st.tabs(["📋 All Students", "➕ Register Student"])

    with tabs[0]:
        section("Student Directory")
        search = st.text_input("🔎 Search by name, email or department", "")
        sql = "SELECT student_id AS ID, name AS Name, email AS Email, phone AS Phone, department AS Department, enrollment_year AS [Enroll Year] FROM Student WHERE 1=1"
        params = []
        if search:
            sql += " AND (name LIKE ? OR email LIKE ? OR department LIKE ?)"
            params += [f"%{search}%"] * 3
        sql += " ORDER BY name"
        df = run_query(sql, params)
        st.info(f"**{len(df)}** student(s)")
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tabs[1]:
        section("Register a New Student")
        with st.form("add_student"):
            r1, r2 = st.columns(2)
            name  = r1.text_input("Full Name *")
            email = r2.text_input("Email *")
            r3, r4, r5 = st.columns(3)
            phone = r3.text_input("Phone")
            dept  = r4.text_input("Department")
            year  = r5.number_input("Enrollment Year", min_value=2000, max_value=2030, value=2024, step=1)
            sub = st.form_submit_button("➕ Register", type="primary")
            if sub:
                if not name or not email:
                    st.error("Name and Email are required.")
                else:
                    try:
                        run_write("""
                            INSERT INTO Student (name, email, phone, department, enrollment_year)
                            VALUES (?,?,?,?,?)
                        """, [name, email, phone or None, dept or None, int(year)])
                        st.success(f"✅ Student **{name}** registered!")
                    except Exception as e:
                        st.error(f"Error: {e}")


# ═══════════════════════════════════════════════════════════
# PAGE: STAFF
# ═══════════════════════════════════════════════════════════
elif page == "👷 Staff":
    st.title("👷 Staff Management")
    tabs = st.tabs(["📋 All Staff", "➕ Add Staff"])

    with tabs[0]:
        section("Staff Directory")
        df = run_query("""
            SELECT staff_id AS ID, name AS Name, email AS Email,
                   phone AS Phone, role AS Role, department AS Department
            FROM Staff ORDER BY name
        """)
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("---")
        section("Staff Performance — Claims Resolved")
        perf = run_query("""
            SELECT sf.name AS [Staff Member], sf.role AS Role,
                   COUNT(cr.claim_id) AS [Claims Resolved],
                   AVG(CAST(DATEDIFF(DAY,cr.claim_date,cr.resolved_date) AS FLOAT)) AS [Avg Days]
            FROM ClaimRequest cr
            JOIN Staff sf ON cr.resolved_by_staff_id=sf.staff_id
            WHERE cr.status='Approved'
            GROUP BY sf.staff_id, sf.name, sf.role
            ORDER BY [Claims Resolved] DESC
        """)
        if not perf.empty:
            st.dataframe(perf, use_container_width=True, hide_index=True)

    with tabs[1]:
        section("Add New Staff Member")
        with st.form("add_staff"):
            r1, r2 = st.columns(2)
            name  = r1.text_input("Full Name *")
            email = r2.text_input("Email *")
            r3, r4, r5 = st.columns(3)
            phone = r3.text_input("Phone")
            role  = r4.selectbox("Role", ["Security", "Admin Officer", "Janitor", "Lost&Found Desk", "Other"])
            dept  = r5.text_input("Department")
            sub = st.form_submit_button("➕ Add Staff", type="primary")
            if sub:
                if not name or not email:
                    st.error("Name and Email are required.")
                else:
                    try:
                        run_write("""
                            INSERT INTO Staff (name, email, phone, role, department)
                            VALUES (?,?,?,?,?)
                        """, [name, email, phone or None, role, dept or None])
                        st.success(f"✅ Staff member **{name}** added!")
                    except Exception as e:
                        st.error(f"Error: {e}")


# ═══════════════════════════════════════════════════════════
# PAGE: NOTIFICATIONS
# ═══════════════════════════════════════════════════════════
elif page == "🔔 Notifications":
    st.title("🔔 Notifications")

    tabs = st.tabs(["📬 All Notifications", "✉️ Send Notification", "✅ Mark as Read"])

    with tabs[0]:
        section("Notification Feed")
        c1, c2 = st.columns(2)
        read_f = c1.selectbox("Read Status", ["All", "Unread", "Read"])
        type_f = c2.selectbox("Type", ["All", "New Match", "Claim Update", "Reminder"])

        sql = """
            SELECT
                n.notification_id AS ID,
                st.name AS Student,
                i.title AS Item,
                n.message AS Message,
                n.notification_type AS Type,
                n.sent_at AS [Sent At],
                CASE WHEN n.is_read=1 THEN 'Read' ELSE 'Unread' END AS [Read Status]
            FROM Notification n
            JOIN Student st ON n.student_id=st.student_id
            JOIN Item i ON n.item_id=i.item_id
            WHERE 1=1
        """
        if read_f == "Unread":
            sql += " AND n.is_read=0"
        elif read_f == "Read":
            sql += " AND n.is_read=1"
        if type_f != "All":
            sql += f" AND n.notification_type='{type_f}'"
        sql += " ORDER BY n.sent_at DESC"

        df = run_query(sql)
        st.info(f"**{len(df)}** notification(s)")
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tabs[1]:
        section("Send a New Notification")
        with st.form("send_notif"):
            students_df = run_query("SELECT student_id, name FROM Student ORDER BY name")
            stu_map = dict(zip(students_df["name"], students_df["student_id"]))
            items_df = run_query("SELECT item_id, CONCAT('#',CAST(item_id AS VARCHAR),' — ',title) AS label FROM Item ORDER BY item_id DESC")
            it_map = dict(zip(items_df["label"], items_df["item_id"]))

            sel_stu  = st.selectbox("Student", list(stu_map.keys()))
            sel_item = st.selectbox("Related Item", list(it_map.keys()))
            notif_type = st.selectbox("Type", ["New Match", "Claim Update", "Reminder"])
            message = st.text_area("Message *")

            sub = st.form_submit_button("📨 Send", type="primary")
            if sub:
                if not message.strip():
                    st.error("Message cannot be empty.")
                else:
                    run_write("""
                        INSERT INTO Notification (student_id, item_id, message, notification_type)
                        VALUES (?,?,?,?)
                    """, [stu_map[sel_stu], it_map[sel_item], message, notif_type])
                    st.success("✅ Notification sent!")

    with tabs[2]:
        section("Mark Notifications as Read")
        unread_df = run_query("""
            SELECT n.notification_id,
                   CONCAT('#',CAST(n.notification_id AS VARCHAR),' | ',st.name,' | ',i.title) AS label
            FROM Notification n
            JOIN Student st ON n.student_id=st.student_id
            JOIN Item i ON n.item_id=i.item_id
            WHERE n.is_read=0
        """)
        if unread_df.empty:
            st.success("All notifications have been read! ✅")
        else:
            notif_map = dict(zip(unread_df["label"], unread_df["notification_id"]))
            sel_notifs = st.multiselect("Select notifications to mark as read", list(notif_map.keys()))
            if st.button("✅ Mark as Read", type="primary"):
                for label in sel_notifs:
                    run_write("UPDATE Notification SET is_read=1 WHERE notification_id=?",
                              [notif_map[label]])
                st.success(f"Marked {len(sel_notifs)} notification(s) as read!")

            if st.button("✅ Mark ALL as Read"):
                run_write("UPDATE Notification SET is_read=1 WHERE is_read=0")
                st.success("All notifications marked as read!")


# ═══════════════════════════════════════════════════════════
# PAGE: ANALYTICS
# ═══════════════════════════════════════════════════════════
elif page == "📈 Analytics":
    st.title("📈 Analytics & Reports")
    tabs = st.tabs([
        "📦 Items Deep Dive",
        "📋 Claims Analysis",
        "🗓️ Long Unclaimed",
        "🏆 Dept. Success Rate",
    ])

    with tabs[0]:
        section("Item Analysis")
        c1, c2 = st.columns(2)

        # Items per location
        with c1:
            st.subheader("Items per Building")
            bld_df = run_query("""
                SELECT l.building AS Building, COUNT(i.item_id) AS Items
                FROM Item i JOIN Location l ON i.location_id=l.location_id
                GROUP BY l.building ORDER BY Items DESC
            """)
            fig = px.bar(bld_df, x="Building", y="Items",
                         color="Items", color_continuous_scale="Purples")
            fig.update_layout(coloraxis_showscale=False, margin=dict(t=10,b=10))
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.subheader("Status per Category")
            cat_status = run_query("""
                SELECT c.name AS Category, i.status AS Status, COUNT(*) AS Count
                FROM Item i JOIN Category c ON i.category_id=c.category_id
                GROUP BY c.name, i.status
            """)
            fig2 = px.bar(cat_status, x="Category", y="Count", color="Status",
                          barmode="stack",
                          color_discrete_map=STATUS_COLORS)
            fig2.update_layout(margin=dict(t=10,b=10))
            st.plotly_chart(fig2, use_container_width=True)

    with tabs[1]:
        section("Claims Deep Dive")
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Claims by Status")
            claim_df = run_query("""
                SELECT status AS Status, COUNT(*) AS Count
                FROM ClaimRequest GROUP BY status
            """)
            fig = px.pie(claim_df, names="Status", values="Count",
                         color="Status", color_discrete_map=CLAIM_COLORS, hole=0.4)
            fig.update_traces(textposition="inside", textinfo="percent+label")
            fig.update_layout(showlegend=False, margin=dict(t=10,b=10))
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.subheader("Items with Multiple Claims")
            multi = run_query("""
                SELECT i.title AS Item, COUNT(cr.claim_id) AS [Total Claims],
                       SUM(CASE WHEN cr.status='Pending'  THEN 1 ELSE 0 END) AS Pending,
                       SUM(CASE WHEN cr.status='Approved' THEN 1 ELSE 0 END) AS Approved,
                       SUM(CASE WHEN cr.status='Rejected' THEN 1 ELSE 0 END) AS Rejected
                FROM ClaimRequest cr JOIN Item i ON cr.item_id=i.item_id
                GROUP BY i.item_id, i.title
                HAVING COUNT(cr.claim_id) > 1
                ORDER BY [Total Claims] DESC
            """)
            st.dataframe(multi, use_container_width=True, hide_index=True)

    with tabs[2]:
        section("Items Unclaimed for 30+ Days")
        long_df = run_query("""
            SELECT item_id AS ID, title AS Title,
                   date_found AS [Date Found],
                   DATEDIFF(DAY, date_found, GETDATE()) AS [Days Unclaimed]
            FROM Item
            WHERE status='Unclaimed'
              AND DATEDIFF(DAY, date_found, GETDATE()) > 30
            ORDER BY [Days Unclaimed] DESC
        """)
        if long_df.empty:
            st.success("No items unclaimed for more than 30 days! 🎉")
        else:
            st.warning(f"⚠️ **{len(long_df)}** item(s) unclaimed for over 30 days")
            fig = px.bar(long_df, x="Title", y="Days Unclaimed",
                         color="Days Unclaimed", color_continuous_scale="Reds",
                         text="Days Unclaimed")
            fig.update_layout(margin=dict(t=10,b=10))
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(long_df, use_container_width=True, hide_index=True)

    with tabs[3]:
        section("Claim Success Rate by Department")
        dept_df = run_query("""
            SELECT st.department AS Department,
                   COUNT(cr.claim_id) AS [Total Claims],
                   SUM(CASE WHEN cr.status='Approved' THEN 1 ELSE 0 END) AS Approved,
                   SUM(CASE WHEN cr.status='Rejected' THEN 1 ELSE 0 END) AS Rejected,
                   ROUND(
                       SUM(CASE WHEN cr.status='Approved' THEN 1 ELSE 0 END)
                       * 100.0 / COUNT(cr.claim_id), 1
                   ) AS [Success Rate %]
            FROM ClaimRequest cr
            JOIN Student st ON cr.student_id=st.student_id
            GROUP BY st.department
            ORDER BY [Success Rate %] DESC
        """)
        fig = px.bar(dept_df, x="Department", y="Success Rate %",
                     color="Success Rate %", color_continuous_scale="Greens",
                     text="Success Rate %")
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        fig.update_layout(margin=dict(t=10,b=80), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(dept_df, use_container_width=True, hide_index=True)
