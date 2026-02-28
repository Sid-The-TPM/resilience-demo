import streamlit as st
import sqlite3
import pandas as pd
import random

@st.cache_data(ttl=10)
def load_ideas():
    conn = sqlite3.connect('resilience.db', check_same_thread=False)
    df = pd.read_sql("SELECT * FROM ideas ORDER BY timestamp DESC", conn)
    conn.close()
    return df

def save_idea(name, company, idea, desc, ai_pct, infra_pct, skills_pct, other_pct):
    conn = sqlite3.connect('resilience.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS ideas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, company TEXT, idea TEXT, desc TEXT,
            ai_pct INTEGER, infra_pct INTEGER, skills_pct INTEGER, other_pct INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute("INSERT INTO ideas (name, company, idea, desc, ai_pct, infra_pct, skills_pct, other_pct) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (name, company, idea, desc, ai_pct, infra_pct, skills_pct, other_pct))
    conn.commit()
    conn.close()

if 'admin_logged' not in st.session_state:
    st.session_state.admin_logged = False

page = st.sidebar.selectbox("Navigate", ["Public Submit", "Public Gallery", "Admin Panel"])

if page == "Public Submit":
    st.header("📝 Submit Your 2030 Business Idea")
    st.info("**Investment categories explained:**\n• **AI Tech**: ML, automation, predictive (highest resilience)\n• **Infra**: Cloud, blockchain (essential)\n• **Skills**: People, leadership (baseline)\n• **Other**: Marketing, office (lowest ROI)")
    
    with st.form("idea_form"):
        col1, col2 = st.columns(2)
        name = col1.text_input("Your Name")
        company = col2.text_input("Company")
        idea = st.text_input("Business Idea", placeholder="AI tutoring for rural India")
        desc = st.text_area("Description", height=80, placeholder="Briefly explain market + value prop")
        
        st.subheader("💰 Investment Allocation (100% total)")
        col_ai, col_infra = st.columns(2)
        ai_pct = col_ai.slider("🤖 AI Tech %", 0, 100, 30, help="Automation, ML, analytics")
        max_remain = 100 - ai_pct
        infra_pct = col_infra.slider("☁️ Infrastructure %", 0, max_remain, 25, help="Cloud, blockchain")
        
        col_skills, col_other = st.columns(2)
        max_remain2 = max_remain - infra_pct
        skills_pct = col_skills.slider("👥 Traditional Skills %", 0, max_remain2, 25, help="Team, leadership")
        other_pct = 100 - ai_pct - infra_pct - skills_pct
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("AI", f"{ai_pct}%")
        col2.metric("Infra", f"{infra_pct}%")
        col3.metric("Skills", f"{skills_pct}%")
        col4.metric("Other", f"{other_pct}%")
        
        submitted = st.form_submit_button("🚀 Submit for Resilience Analysis!", type="primary")
        if submitted and idea:
            save_idea(name, company, idea, desc, ai_pct, infra_pct, skills_pct, other_pct)
            st.success("✅ Submitted! Check Public Gallery.")
            st.balloons()
            st.rerun()

elif page == "Public Gallery":
    st.header("👥 Live Ideas Gallery")
    df = load_ideas()
    if not df.empty:
        for _, row in df.iterrows():
            with st.expander(f"#{row['id']} {row['name']} - {row['company']}: {row['idea']}"):
                st.write(f"**Description:** {row['desc']}")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("AI", f"{row['ai_pct']}%")
                col2.metric("Infra", f"{row['infra_pct']}%")
                col3.metric("Skills", f"{row['skills_pct']}%")
                col4.metric("Other", f"{row['other_pct']}%")
    else:
        st.info("🚀 No submissions yet—be the first visionary!")

elif page == "Admin Panel":
    if not st.session_state.admin_logged:
        st.header("🔐 Admin Login")
        password = st.text_input("Demo Host Key:", type="password")
        if st.button("Enter Admin") and password == "1234":
            st.session_state.admin_logged = True
            st.rerun()
        st.stop()
    
    st.header("🔧 Resilience Analysis Dashboard")
    df = load_ideas()
    if df.empty:
        st.warning("⏳ No ideas submitted yet.")
        st.stop()
    
    # Idea selection
    selected_id = st.selectbox("Select Idea to Analyze", df['id'].tolist(), 
                              format_func=lambda x: f"#{x}: {df[df['id']==x]['idea'].iloc[0][:50]}...")
    selected = df[df['id'] == selected_id].iloc[0]
    
    st.subheader(f"**Analyzing: {selected['idea']}**")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("AI Invest", f"{selected['ai_pct']}%")
    col2.metric("Infra", f"{selected['infra_pct']}%")
    col3.metric("Skills", f"{selected['skills_pct']}%")
    col4.metric("Other", f"{selected['other_pct']}%")
    
    # Transparent Base Resilience Calculation
    st.subheader("🧮 Base Resilience Score (2030 Trends)")
    base_calc = f"(AI×1.5 + Infra×1.2 + Skills×1.1 + Other×0.8) ÷ 1.2"
    base_score = int((selected['ai_pct']*1.5 + selected['infra_pct']*1.2 + 
                     selected['skills_pct']*1.1 + selected['other_pct']*0.8) / 1.2)
    st.metric("2030 Resilience", f"{base_score}%", "Realistic range: 45-92%")
    st.latex(base_calc)
    st.caption("**AI highest multiplier (future-proof), Other lowest (commodity spend)**")
    
    # Disruption Analysis
    disruption = st.selectbox("Test Disruption Scenario", [
        "AI Acceleration", "Talent Shortage", "Market Collapse", 
        "Supply Chain Crisis", "Regulatory Shock"
    ])
    
    if st.button("⚡ Calculate Disruption Impact", type="primary"):
        impacts = {
            "AI Acceleration": {"score": -8, "advice": "AI:50%+, Skills:30%. Automate aggressively.", "ideal": (50,20,30,0)},
            "Talent Shortage": {"score": -12, "advice": "Skills:40%+, partner gig platforms.", "ideal": (25,20,40,15)},
            "Market Collapse": {"score": -15, "advice": "Infra:35%+ for pivots. Diversify revenue.", "ideal": (20,35,30,15)},
            "Supply Chain Crisis": {"score": -10, "advice": "AI:45% predictive + local Infra.", "ideal": (45,25,20,10)},
            "Regulatory Shock": {"score": -6, "advice": "Skills:35% compliance + AI audit trails.", "ideal": (25,20,35,20)}
        }
        
        disruption_data = impacts[disruption]
        final_score = max(40, base_score + disruption_data["score"])
        
        col_score, col_delta = st.columns([2,1])
        col_score.metric("Post-Disruption Score", f"{final_score}%", delta=disruption_data["score"])
        col_delta.error(f"Δ{disruption_data['score']}%")
        
        # Ideal allocation
        st.subheader("🎯 Recommended Pivot Allocation")
        ideal_ai, ideal_infra, ideal_skills, ideal_other = disruption_data["ideal"]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🎯 AI %", ideal_ai, delta=ideal_ai-selected['ai_pct'])
        col2.metric("🎯 Infra %", ideal_infra, delta=ideal_infra-selected['infra_pct'])
        col3.metric("🎯 Skills %", ideal_skills, delta=ideal_skills-selected['skills_pct'])
        col4.metric("🎯 Other %", ideal_other, delta=ideal_other-selected['other_pct'])
        
        st.info(f"**Action Plan:** {disruption_data['advice']}")
        st.success("✨ Perfect for live demo: 'Watch this idea survive ANY crisis!'")

st.markdown("---")
st.caption("🔥 Resilience 2030 – Agile Chennai Demo")
