from activity import log_activity, load_activities
import streamlit as st
import pandas as pd
import plotly.express as px
from data import load_leads, add_lead, delete_lead
from ai_helper import get_lead_insight, generate_followup_email, get_lead_score

st.set_page_config(page_title="SalesAI CRM", page_icon="🤝", layout="wide")

# ── CUSTOM CSS ──────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #f0f4f8; }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0070d2 0%, #005fb2 100%);
    }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] .stRadio label { 
        font-size: 15px !important;
        padding: 8px 0 !important;
    }

    /* Cards */
    .crm-card {
        background: white;
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 14px;
        border: 1px solid #e0e7ef;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: white;
        border-radius: 12px;
        padding: 16px 20px;
        border: 1px solid #e0e7ef;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    /* Badges */
    .badge-hot {
        background: #fde8e8; color: #c0392b;
        padding: 3px 12px; border-radius: 99px;
        font-size: 12px; font-weight: 600;
    }
    .badge-warm {
        background: #fef3cd; color: #b7770d;
        padding: 3px 12px; border-radius: 99px;
        font-size: 12px; font-weight: 600;
    }
    .badge-cold {
        background: #dbeafe; color: #1e40af;
        padding: 3px 12px; border-radius: 99px;
        font-size: 12px; font-weight: 600;
    }

    /* AI insight box */
    .ai-box {
        background: #f0f7ff;
        border-left: 4px solid #0070d2;
        border-radius: 0 10px 10px 0;
        padding: 16px 20px;
        margin-top: 12px;
        font-size: 15px;
        line-height: 1.7;
    }

    /* Page title */
    .page-title {
        font-size: 26px;
        font-weight: 700;
        color: #0d1b2a;
        margin-bottom: 4px;
    }
    .page-sub {
        font-size: 14px;
        color: #6b7a8d;
        margin-bottom: 24px;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 8px !important;
        font-weight: 500 !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
    }

    /* Inputs */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        border-radius: 8px !important;
        border: 1px solid #d1d9e0 !important;
    }

    /* Divider */
    hr { border-color: #e0e7ef !important; }

    /* Expander */
    .streamlit-expanderHeader {
        background: white !important;
        border-radius: 10px !important;
        border: 1px solid #e0e7ef !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

# ── SIDEBAR ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🤝 SalesAI CRM")
    st.markdown("*Inspired by Salesforce Einstein*")
    st.divider()
    page = st.radio("", ["📊 Dashboard", "👥 Leads", "🗂️ Pipeline", "➕ Add Lead", "✉️ Email Generator", "🤖 Objection Handler", "📋 Activity Log"])
    st.divider()
    leads_all = load_leads()
    st.markdown(f"**{len(leads_all)}** total leads")
    st.markdown(f"🔥 **{len([l for l in leads_all if l['tag']=='hot'])}** hot")
    st.markdown(f"🌤️ **{len([l for l in leads_all if l['tag']=='warm'])}** warm")
    st.markdown(f"❄️ **{len([l for l in leads_all if l['tag']=='cold'])}** cold")

# ── DASHBOARD ───────────────────────────────────────────
if page == "📊 Dashboard":
    st.markdown('<div class="page-title">Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Overview of your sales pipeline</div>', unsafe_allow_html=True)

    leads = load_leads()

    if not leads:
        st.info("No leads yet. Go to ➕ Add Lead to get started.")
    else:
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Leads", len(leads))
        col2.metric("Hot 🔥", len([l for l in leads if l["tag"] == "hot"]))
        col3.metric("Warm 🌤️", len([l for l in leads if l["tag"] == "warm"]))
        col4.metric("Cold ❄️", len([l for l in leads if l["tag"] == "cold"]))

        st.markdown("---")

        # Charts row
        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("Leads by Stage")
            df = pd.DataFrame(leads)
            stage_counts = df["stage"].value_counts().reset_index()
            stage_counts.columns = ["Stage", "Count"]
            fig1 = px.bar(stage_counts, x="Stage", y="Count",
                         color="Stage",
                         color_discrete_sequence=["#0070d2","#00a1e0","#1589ee","#005fb2","#032d60","#0d1b2a"],
                         template="plotly_white")
            fig1.update_layout(showlegend=False, margin=dict(t=10,b=10))
            st.plotly_chart(fig1, use_container_width=True)

        with col_b:
            st.subheader("Leads by Tag")
            tag_counts = df["tag"].value_counts().reset_index()
            tag_counts.columns = ["Tag", "Count"]
            fig2 = px.pie(tag_counts, names="Tag", values="Count",
                         color="Tag",
                         color_discrete_map={"hot":"#e74c3c","warm":"#f39c12","cold":"#3498db"},
                         template="plotly_white",
                         hole=0.4)
            fig2.update_layout(margin=dict(t=10,b=10))
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("---")
        st.subheader("All Leads")
        df_display = df[["name","company","stage","tag","email"]].copy()
        st.dataframe(df_display, use_container_width=True, hide_index=True)

        # CSV Export
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📁 Export All Leads to CSV",
            data=csv,
            file_name="leads.csv",
            mime="text/csv",
            use_container_width=True
        )

# ── LEADS ───────────────────────────────────────────────
elif page == "👥 Leads":
    st.markdown('<div class="page-title">Lead Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">View, analyse and manage your leads</div>', unsafe_allow_html=True)

    leads = load_leads()

    if not leads:
        st.info("No leads found. Add one first!")
    else:
        col_search, col_filter = st.columns([3,1])
        search = col_search.text_input("🔍 Search by name or company", label_visibility="collapsed", placeholder="Search by name or company...")
        tag_filter = col_filter.selectbox("Filter", ["All", "hot", "warm", "cold"], label_visibility="collapsed")

        if search:
            leads = [l for l in leads if search.lower() in l["name"].lower()
                     or search.lower() in l["company"].lower()]
        if tag_filter != "All":
            leads = [l for l in leads if l["tag"] == tag_filter]

        st.markdown(f"Showing **{len(leads)}** leads")

        for lead in leads:
            emoji = '🔥' if lead['tag']=='hot' else '🌤️' if lead['tag']=='warm' else '❄️'
            badge = f'<span class="badge-{lead["tag"]}">{lead["tag"].upper()}</span>'

            with st.expander(f"{emoji}  {lead['name']} — {lead['company']}  |  {lead['stage']}"):
                st.markdown(f"""
                <div class="crm-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
                        <div>
                            <span style="font-size:20px;font-weight:700;">{lead['name']}</span>
                            &nbsp;&nbsp;{badge}
                        </div>
                        <span style="color:#6b7a8d;font-size:14px;">{lead['stage']}</span>
                    </div>
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:14px;color:#444;">
                        <div>📧 {lead['email'] or '—'}</div>
                        <div>📞 {lead['phone'] or '—'}</div>
                        <div>🏢 {lead['company']}</div>
                    </div>
                    <div style="margin-top:12px;padding:12px;background:#f8fafc;border-radius:8px;font-size:14px;color:#555;">
                        📝 {lead['notes'] or 'No notes added.'}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                col1, col2, col3, col4 = st.columns([2,2,2,1])

                with col1:
                    if st.button("🤖 Get AI Insight", key=f"insight_{lead['id']}", use_container_width=True):
                        with st.spinner("Analysing with AI..."):
                            insight = get_lead_insight(
                                lead["name"], lead["company"],
                                lead["stage"], lead["notes"]
                            )
                        log_activity("🤖 AI Insight generated", lead["name"], lead["company"])
                        st.markdown(f'<div class="ai-box">{insight}</div>', unsafe_allow_html=True)

                with col2:
                    if st.button("📊 Score this Lead", key=f"score_{lead['id']}", use_container_width=True):
                        with st.spinner("Scoring lead..."):
                            score = get_lead_score(
                                lead["name"], lead["company"],
                                lead["stage"], lead["notes"]
                            )
                        log_activity("📊 Lead scored", lead["name"], lead["company"])
                        st.markdown(f'<div class="ai-box">{score}</div>', unsafe_allow_html=True)

                with col3:
                    if st.button("✉️ Generate Email", key=f"email_{lead['id']}", use_container_width=True):
                        with st.spinner("Writing email..."):
                            email_text = generate_followup_email(
                                lead["name"], lead["company"], lead["notes"]
                            )
                        log_activity("✉️ Email generated", lead["name"], lead["company"])
                        st.markdown(f'<div class="ai-box">{email_text}</div>', unsafe_allow_html=True)

                with col4:
                    if st.button("🗑️ Delete", key=f"del_{lead['id']}", use_container_width=True):
                        delete_lead(lead["id"])
                        st.rerun()

                # Timestamp
                if lead.get("created_at"):
                    st.caption(f"🕒 Added on {lead['created_at']}")

# ── ADD LEAD ────────────────────────────────────────────
elif page == "➕ Add Lead":
    st.markdown('<div class="page-title">Add New Lead</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Fill in the details below to add a new lead</div>', unsafe_allow_html=True)

    with st.form("add_lead_form"):
        st.markdown('<div class="crm-card">', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        name = col1.text_input("👤 Name *")
        company = col2.text_input("🏢 Company *")

        col3, col4 = st.columns(2)
        email = col3.text_input("📧 Email")
        phone = col4.text_input("📞 Phone")

        notes = st.text_area("📝 Interaction Notes (used for AI insights)", height=130,
                             placeholder="e.g. Had a great intro call. Budget confirmed ₹30L. Decision by Q3. Main concern is onboarding time.")

        col5, col6 = st.columns(2)
        stage = col5.selectbox("📌 Stage", ["Prospect", "Qualified", "Demo", "Proposal", "Closed Won", "Closed Lost"])
        tag = col6.selectbox("🏷️ Tag", ["hot", "warm", "cold"])

        st.markdown('</div>', unsafe_allow_html=True)

        submitted = st.form_submit_button("✅ Save Lead", use_container_width=True)
        if submitted:
            if not name or not company:
                st.error("Name and Company are required.")
            else:
                add_lead(name, company, email, phone, notes, stage, tag)
                log_activity("➕ Lead added", name, company)
                st.success(f"🎉 Lead '{name}' from {company} added successfully!")
                st.balloons()

# ── EMAIL GENERATOR ─────────────────────────────────────
elif page == "✉️ Email Generator":
    st.markdown('<div class="page-title">AI Email Generator</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Generate personalised follow-up emails instantly</div>', unsafe_allow_html=True)

    leads = load_leads()

    with st.form("email_form"):
        st.markdown('<div class="crm-card">', unsafe_allow_html=True)

        if leads:
            options = {f"{l['name']} – {l['company']}": l for l in leads}
            selected = st.selectbox("📋 Pick a lead", ["Manual entry"] + list(options.keys()))
            if selected != "Manual entry":
                lead = options[selected]
                name = lead["name"]
                company = lead["company"]
                notes = lead["notes"]
                st.info(f"Using notes from {lead['name']}'s profile.")
            else:
                col1, col2 = st.columns(2)
                name = col1.text_input("👤 Lead Name")
                company = col2.text_input("🏢 Company")
                notes = st.text_area("📝 Context / Notes")
        else:
            col1, col2 = st.columns(2)
            name = col1.text_input("👤 Lead Name")
            company = col2.text_input("🏢 Company")
            notes = st.text_area("📝 Context / Notes")

        st.markdown('</div>', unsafe_allow_html=True)
        submitted = st.form_submit_button("✉️ Generate Email", use_container_width=True)

    if submitted:
        if not name or not company:
            st.error("Name and company are required.")
        else:
            with st.spinner("✍️ Writing your personalised email..."):
                email_text = generate_followup_email(name, company, notes)
            st.markdown("### Generated Email")
            st.markdown(f'<div class="ai-box">{email_text}</div>', unsafe_allow_html=True)
            st.text_area("📋 Copy from here:", email_text, height=300)

# ── PIPELINE KANBAN ─────────────────────────────────────
elif page == "🗂️ Pipeline":
    st.markdown('<div class="page-title">Sales Pipeline</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Drag-and-drop style view of your leads by stage</div>', unsafe_allow_html=True)

    leads = load_leads()

    stages = ["Prospect", "Qualified", "Demo", "Proposal", "Closed Won", "Closed Lost"]
    stage_colors = {
        "Prospect": "#e8f4fd",
        "Qualified": "#fff3cd",
        "Demo": "#e8f8e8",
        "Proposal": "#f3e8fd",
        "Closed Won": "#d4edda",
        "Closed Lost": "#f8d7da"
    }
    stage_icons = {
        "Prospect": "🔍",
        "Qualified": "✅",
        "Demo": "🖥️",
        "Proposal": "📄",
        "Closed Won": "🏆",
        "Closed Lost": "❌"
    }

    if not leads:
        st.info("No leads yet. Add some leads first!")
    else:
        cols = st.columns(6)
        for i, stage in enumerate(stages):
            stage_leads = [l for l in leads if l["stage"] == stage]
            with cols[i]:
                st.markdown(f"""
                <div style="background:{stage_colors[stage]};border-radius:10px;padding:10px;min-height:400px;">
                    <div style="font-weight:700;font-size:13px;margin-bottom:8px;color:#333;">
                        {stage_icons[stage]} {stage}
                        <span style="background:white;border-radius:99px;padding:1px 8px;font-size:11px;margin-left:4px;">{len(stage_leads)}</span>
                    </div>
                """, unsafe_allow_html=True)

                for lead in stage_leads:
                    tag_colors = {"hot": "#e74c3c", "warm": "#f39c12", "cold": "#3498db"}
                    color = tag_colors.get(lead["tag"], "#999")
                    st.markdown(f"""
                    <div style="background:white;border-radius:8px;padding:10px;margin-bottom:8px;
                                border-left:3px solid {color};box-shadow:0 1px 4px rgba(0,0,0,0.08);">
                        <div style="font-weight:600;font-size:13px;color:#0d1b2a;">{lead['name']}</div>
                        <div style="font-size:11px;color:#6b7a8d;margin-top:2px;">{lead['company']}</div>
                        <div style="font-size:11px;margin-top:4px;">
                            <span style="background:{color};color:white;padding:1px 7px;border-radius:99px;">
                                {lead['tag']}
                            </span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("</div>", unsafe_allow_html=True)

# ── OBJECTION HANDLER ───────────────────────────────────
elif page == "🤖 Objection Handler":
    st.markdown('<div class="page-title">AI Objection Handler</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Paste a customer objection — get the perfect response instantly</div>', unsafe_allow_html=True)

    with st.form("objection_form"):
        objection = st.text_area("💬 Customer Objection", height=120,
                                 placeholder='e.g. "Your product is too expensive compared to competitors."')
        col1, col2 = st.columns(2)
        industry = col1.text_input("🏢 Industry (optional)", placeholder="e.g. Retail, SaaS, Healthcare")
        product = col2.text_input("📦 Your Product (optional)", placeholder="e.g. CRM Software")
        submitted = st.form_submit_button("🤖 Handle this Objection", use_container_width=True)

    if submitted:
        if not objection:
            st.error("Please enter a customer objection.")
        else:
            with st.spinner("Thinking of the best response..."):
                from ai_helper import ask_ai
                prompt = f"""
                You are an expert sales coach. A customer said: "{objection}"
                Industry: {industry or 'General'}
                Product: {product or 'SaaS CRM Software'}

                Give a response in this format:
                UNDERSTAND: (acknowledge their concern in 1 sentence)
                REFRAME: (reframe the objection positively in 1-2 sentences)
                RESPONSE: (the exact words the salesperson should say, 2-3 sentences)
                FOLLOW UP QUESTION: (one question to keep the conversation going)
                """
                result = ask_ai(prompt)
            st.markdown(f'<div class="ai-box">{result}</div>', unsafe_allow_html=True)

# ── ACTIVITY LOG ────────────────────────────────────────
elif page == "📋 Activity Log":
    st.markdown('<div class="page-title">Activity Log</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Every action tracked automatically</div>', unsafe_allow_html=True)

    activities = load_activities()

    if not activities:
        st.info("No activity yet. Start using the app and actions will appear here!")
    else:
        st.markdown(f"**{len(activities)}** total actions logged")
        st.divider()
        for act in activities:
            col1, col2 = st.columns([3,1])
            with col1:
                st.markdown(f"""
                <div class="crm-card" style="padding:12px 16px;margin-bottom:8px;">
                    <span style="font-size:15px;">{act['action']}</span>
                    <span style="color:#6b7a8d;font-size:14px;"> — {act['lead']} at {act['company']}</span>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div style="padding-top:18px;font-size:12px;color:#6b7a8d;text-align:right;">
                    🕒 {act['time']}
                </div>
                """, unsafe_allow_html=True)