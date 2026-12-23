import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import plotly.express as px
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from datetime import datetime
from textblob import TextBlob
import io

# Set page configuration with professional theme
st.set_page_config(
    page_title="Institutional Quality & Feedback Portal", 
    page_icon="🎓", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS Styling for Professional Corporate UI
st.markdown("""
    <style>
    .main {
        background-color: #F8FAFC;
    }
    .stButton>button {
        background-color: #1E3A8A;
        color: white;
        border-radius: 6px;
        font-weight: bold;
        border: none;
        padding: 0.5rem 1rem;
    }
    .stButton>button:hover {
        background-color: #3B82F6;
        color: white;
    }
    h1, h2, h3 {
        color: #1E3A8A;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# DATABASE INITIALIZATION (RBAC ENABLED)
# ==========================================
def init_db():
    conn = sqlite3.connect('portal_database.db')
    cursor = conn.cursor()
    
    # Users table with Role ('Student' or 'Admin')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            student_id TEXT PRIMARY KEY,
            name TEXT,
            password TEXT,
            department TEXT,
            role TEXT
        )
    ''')
    
    # Pre-seed a default Administrator account if not exists
    cursor.execute("SELECT * FROM users WHERE student_id = 'admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users VALUES ('admin', 'System Administrator', 'admin123', 'Administration', 'Admin')")
    
    # Feedback table with per-option notes and photo storage
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            department TEXT,
            year_of_study TEXT,
            teaching_quality INTEGER,
            teaching_note TEXT,
            infrastructure INTEGER,
            infrastructure_note TEXT,
            laboratories INTEGER,
            laboratories_note TEXT,
            library_facilities INTEGER,
            library_note TEXT,
            curriculum_relevance INTEGER,
            curriculum_note TEXT,
            extracurricular_activities INTEGER,
            extracurricular_note TEXT,
            image_name TEXT,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Session State Initialization
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = ""
    st.session_state.user_name = ""
    st.session_state.user_dept = ""
    st.session_state.user_role = ""

# ==========================================
# AUTHENTICATION: LOGIN & SIGN UP PAGE
# ==========================================
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h2 style='text-align: center; color: #1E3A8A;'>🎓 Institutional Portal Login</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #64748B;'>Role-Based Quality Assurance & Analytics Platform</p>", unsafe_allow_html=True)
        
        tab_login, tab_signup = st.tabs(["🔑 Secure Login", "📝 Student Registration"])
        
        with tab_login:
            st.markdown("### Authentication")
            login_id = st.text_input("User ID / Student ID (e.g., admin or STU1001)", key="login_id")
            login_pass = st.text_input("Password", type="password", key="login_pass")
            
            if st.button("Log In to Portal", use_container_width=True):
                conn = sqlite3.connect('portal_database.db')
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE student_id = ? AND password = ?", (login_id, login_pass))
                user = cursor.fetchone()
                conn.close()
                
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user[0]
                    st.session_state.user_name = user[1]
                    st.session_state.user_dept = user[3]
                    st.session_state.user_role = user[4]
                    st.success(f"Welcome back, {user[1]} ({user[4]})!")
                    st.rerun()
                else:
                    st.error("Invalid User ID or Password.")

        with tab_signup:
            st.markdown("### Register Student Account")
            new_id = st.text_input("Choose Student ID (e.g., STU1001)", key="new_id")
            new_name = st.text_input("Full Name", key="new_name")
            new_dept = st.selectbox("Department", ['Computer Science', 'Electronics', 'Mechanical', 'Business', 'Humanities'], key="new_dept")
            new_pass = st.text_input("Create Password", type="password", key="new_pass")
            
            if st.button("Register Account", use_container_width=True):
                if new_id and new_name and new_pass:
                    conn = sqlite3.connect('portal_database.db')
                    cursor = conn.cursor()
                    try:
                        cursor.execute("INSERT INTO users (student_id, name, password, department, role) VALUES (?, ?, ?, ?, ?)",
                                       (new_id, new_name, new_pass, new_dept, 'Student'))
                        conn.commit()
                        conn.close()
                        st.success("Account created successfully! Please switch to the Login tab.")
                    except sqlite3.IntegrityError:
                        conn.close()
                        st.error("User ID already exists.")
                else:
                    st.warning("Please fill in all fields.")

# ==========================================
# MAIN DASHBOARD (ROLE-BASED ACCESS CONTROL)
# ==========================================
else:
    st.sidebar.markdown(f"### 🏛️ Portal Menu")
    st.sidebar.markdown(f"**User:** {st.session_state.user_name}")
    st.sidebar.markdown(f"**Role:** `{st.session_state.user_role}`")
    st.sidebar.markdown(f"**Dept:** {st.session_state.user_dept}")
    st.sidebar.divider()
    
    # Role-Based Routing
    if st.session_state.user_role == 'Student':
        app_mode = st.sidebar.radio("Navigation", ["📋 Submit Feedback Form", "📊 Student Analytics Overview"])
    else:
        app_mode = st.sidebar.radio("Navigation", ["📊 Executive Analytics Intelligence"])
    
    if st.sidebar.button("🚪 Secure Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

    # ==========================================
    # 1. STUDENT FEEDBACK FORM VIEW
    # ==========================================
    if app_mode == "📋 Submit Feedback Form":
        st.title("📋 Comprehensive Institutional Evaluation Form")
        st.markdown("Please evaluate each core parameter professionally. You can attach specific notes and upload visual proof (photos) where applicable.")
        
        with st.form("professional_feedback_form"):
            
            st.subheader("1. General Information")
            col1, col2 = st.columns(2)
            with col1:
                dept = st.selectbox("Department", ['Computer Science', 'Electronics', 'Mechanical', 'Business', 'Humanities'], 
                                    index=['Computer Science', 'Electronics', 'Mechanical', 'Business', 'Humanities'].index(st.session_state.user_dept) if st.session_state.user_dept in ['Computer Science', 'Electronics', 'Mechanical', 'Business', 'Humanities'] else 0)
            with col2:
                year = st.selectbox("Academic Year", ['1st Year', '2nd Year', '3rd Year', '4th Year'])
            
            st.divider()
            
            rating_options = {
                "5 - Excellent": 5,
                "4 - Very Good": 4,
                "3 - Satisfactory": 3,
                "2 - Fair": 2,
                "1 - Needs Improvement": 1
            }

            st.subheader("2. Detailed Parameter Evaluation & Specific Notes")
            
            st.markdown("#### 👨‍🏫 Teaching Quality & Faculty Support")
            t_qual = st.selectbox("Rating", list(rating_options.keys()), index=1, key="t_qual")
            t_note = st.text_area("Specific note regarding Teaching Quality:", placeholder="Mention specific teaching methods or subjects...", key="t_note")
            
            st.markdown("---")
            st.markdown("#### 🏢 Campus Infrastructure & Canteen")
            infra = st.selectbox("Rating", list(rating_options.keys()), index=2, key="infra")
            infra_note = st.text_area("Specific note regarding Infrastructure:", placeholder="Mention classroom seating, lighting, or cleanliness...", key="infra_note")
            
            st.markdown("---")
            st.markdown("#### 🔬 Laboratories & Equipment Condition")
            labs = st.selectbox("Rating", list(rating_options.keys()), index=1, key="labs")
            labs_note = st.text_area("Specific note regarding Laboratories:", placeholder="Mention broken hardware, software versions, or kit availability...", key="labs_note")
            
            st.markdown("---")
            st.markdown("#### 📚 Library Facilities & Resources")
            lib = st.selectbox("Rating", list(rating_options.keys()), index=1, key="lib")
            lib_note = st.text_area("Specific note regarding Library:", placeholder="Mention book availability, seating, or digital access...", key="lib_note")
            
            st.markdown("---")
            st.markdown("#### 📖 Curriculum Relevance & Industry Alignment")
            curr = st.selectbox("Rating", list(rating_options.keys()), index=1, key="curr")
            curr_note = st.text_area("Specific note regarding Curriculum:", placeholder="Mention syllabus relevance, coding standards, or projects...", key="curr_note")
            
            st.markdown("---")
            st.markdown("#### ⚽ Extracurricular Activities & Clubs")
            extra = st.selectbox("Rating", list(rating_options.keys()), index=2, key="extra")
            extra_note = st.text_area("Specific note regarding Extracurriculars:", placeholder="Mention sports, cultural events, or student clubs...", key="extra_note")

            st.divider()

            st.subheader("3. Visual Evidence / Photo Upload (Optional)")
            uploaded_file = st.file_uploader("Upload an image (PNG, JPG) related to infrastructure, labs, or campus facilities:", type=['png', 'jpg', 'jpeg'])
            
            image_filename = ""
            if uploaded_file is not None:
                image_filename = uploaded_file.name
                st.image(uploaded_file, caption="Uploaded Evidence Preview", width=300)

            st.markdown("")
            submit_btn = st.form_submit_button("Submit Official Evaluative Feedback", use_container_width=True)
            
            if submit_btn:
                conn = sqlite3.connect('portal_database.db')
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO feedback (
                        student_id, department, year_of_study, 
                        teaching_quality, teaching_note,
                        infrastructure, infrastructure_note,
                        laboratories, laboratories_note,
                        library_facilities, library_note,
                        curriculum_relevance, curriculum_note,
                        extracurricular_activities, extracurricular_note,
                        image_name, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    st.session_state.user_id, dept, year,
                    rating_options[t_qual], t_note,
                    rating_options[infra], infra_note,
                    rating_options[labs], labs_note,
                    rating_options[lib], lib_note,
                    rating_options[curr], curr_note,
                    rating_options[extra], extra_note,
                    image_filename, datetime.now().strftime("%Y-%m-%d %H:%M")
                ))
                conn.commit()
                conn.close()
                st.success("🎉 Success! Your official institutional feedback with notes and visual records has been securely saved.")

    # ==========================================
    # 2. STUDENT ANALYTICS OVERVIEW (ANONYMOUS & SIMPLE)
    # ==========================================
    elif app_mode == "📊 Student Analytics Overview":
        st.title("📊 Institutional Performance Overview")
        st.markdown("Viewing anonymous, aggregated institutional performance metrics across core categories.")
        
        conn = sqlite3.connect('portal_database.db')
        df = pd.read_sql("SELECT * FROM feedback", conn)
        conn.close()
        
        if df.empty:
            st.info("No feedback submissions available yet to display analytics.")
        else:
            rating_cols = [
                'teaching_quality', 'infrastructure', 'laboratories', 
                'library_facilities', 'curriculum_relevance', 'extracurricular_activities'
            ]
            
            # Simple Summary Cards (No Student Names or IDs exposed)
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Submissions Received", len(df))
            col2.metric("Active Departments", df['department'].nunique())
            col3.metric("Overall Institution Score", f"{df[rating_cols].mean().mean():.2f} / 5.0")
            
            st.divider()
            
            # Clean Parameter Rankings Bar Chart
            st.markdown("### Average Rating by Institutional Category")
            mean_scores = df[rating_cols].mean().reset_index()
            mean_scores.columns = ['Category', 'Average_Rating']
            mean_scores['Category'] = mean_scores['Category'].str.replace('_', ' ').str.title()
            mean_scores = mean_scores.sort_values(by='Average_Rating', ascending=True)
            
            fig_bar = px.bar(mean_scores, x='Average_Rating', y='Category', orientation='h',
                             text='Average_Rating', color='Average_Rating', color_continuous_scale='Blues',
                             template='plotly_white')
            fig_bar.update_traces(texttemplate='%{text:.2f}', textposition='outside')
            fig_bar.update_layout(xaxis_range=[0, 5.5])
            st.plotly_chart(fig_bar, use_container_width=True)
            
            st.divider()
            
            # Department Heatmap Matrix
            st.markdown("### Department Performance Heatmap Matrix")
            dept_summary = df.groupby('department')[rating_cols].mean()
            dept_summary.columns = [col.replace('_', ' ').title() for col in dept_summary.columns]
            
            fig_heat = px.imshow(dept_summary, text_auto='.2f', color_continuous_scale='Blues',
                                 template='plotly_white')
            st.plotly_chart(fig_heat, use_container_width=True)

    # ==========================================
    # 3. ADMIN ANALYTICS & NLP DASHBOARD VIEW
    # ==========================================
    elif app_mode == "📊 Executive Analytics Intelligence":
        st.title("📊 Executive Institutional Analytics & NLP Intelligence")
        st.markdown("Restricted Administrator Dashboard: Aggregated metrics, Machine Learning segmentation, qualitative NLP sentiment analysis, and report exports.")
        
        conn = sqlite3.connect('portal_database.db')
        df = pd.read_sql("SELECT * FROM feedback", conn)
        conn.close()
        
        if df.empty:
            st.info("No feedback submissions available yet in the database.")
        else:
            rating_cols = [
                'teaching_quality', 'infrastructure', 'laboratories', 
                'library_facilities', 'curriculum_relevance', 'extracurricular_activities'
            ]
            
            st.sidebar.divider()
            st.sidebar.markdown("### 🔍 Analytics Filters")
            filter_dept = st.sidebar.selectbox("Filter Department", ['All'] + list(df['department'].unique()))
            
            filtered_df = df.copy()
            if filter_dept != 'All':
                filtered_df = filtered_df[filtered_df['department'] == filter_dept]
                
            # Metrics Cards
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Submissions", len(filtered_df))
            col2.metric("Active Departments", filtered_df['department'].nunique())
            col3.metric("Overall Institution Score", f"{filtered_df[rating_cols].mean().mean():.2f} / 5.0")
            
            image_count = filtered_df['image_name'].replace('', np.nan).dropna().count() if 'image_name' in filtered_df.columns else 0
            col4.metric("Evidence Photos Linked", image_count)
            
            st.divider()

            # Automated Excel Report Export Button
            st.subheader("📥 Executive Report Export")
            st.markdown("Download full filtered analytics and qualitative response logs into a professional Excel workbook.")
            
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                filtered_df.to_excel(writer, sheet_name='Feedback_Data', index=False)
            output.seek(0)
            
            st.download_button(
                label="📊 Download Excel Executive Report (.xlsx)",
                data=output,
                file_name=f"Institutional_Feedback_Report_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            st.divider()
            
            # Machine Learning Clustering
            st.subheader("🤖 Machine Learning: Satisfaction Segmentation (K-Means)")
            if len(filtered_df) >= 3:
                X = filtered_df[rating_cols]
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(X)
                
                kmeans = KMeans(n_clusters=min(3, len(filtered_df)), random_state=42, n_init=10)
                filtered_df['Cluster'] = kmeans.fit_predict(X_scaled)
                cluster_map = {0: 'Highly Satisfied Tier', 1: 'Infrastructure-Critical Tier', 2: 'Moderate Tier'}
                filtered_df['Segment'] = filtered_df['Cluster'].map(cluster_map).fillna('Moderate Tier')
                
                fig_cluster = px.histogram(filtered_df, x='department', color='Segment',
                                           title="Student Satisfaction Clusters Across Departments",
                                           barmode='group', template='plotly_white',
                                           color_discrete_sequence=px.colors.qualitative.Bold)
                st.plotly_chart(fig_cluster, use_container_width=True)
            else:
                st.info("At least 3 feedback submissions are required to unlock Machine Learning cluster charts.")
                
            st.divider()
            
            # NLP Sentiment Analysis on Notes Section
            st.subheader("📝 NLP Sentiment Analysis on Student Notes")
            st.markdown("Analyzing emotional polarity (-1.0 Negative to +1.0 Positive) of specific qualitative notes.")
            
            note_cols_list = ['teaching_note', 'infrastructure_note', 'laboratories_note', 'library_note', 'curriculum_note', 'extracurricular_note']
            sentiment_records = []
            for col in note_cols_list:
                if col in filtered_df.columns:
                    for note in filtered_df[col].dropna():
                        if str(note).strip() != "":
                            polarity = TextBlob(str(note)).sentiment.polarity
                            sentiment_records.append({'Parameter': col.replace('_note', '').title(), 'Sentiment Polarity': polarity})
            
            if sentiment_records:
                sent_df = pd.DataFrame(sentiment_records)
                fig_sent = px.box(sent_df, x='Parameter', y='Sentiment Polarity', color='Parameter',
                                  title="Qualitative Note Sentiment Distribution by Category", template='plotly_white')
                st.plotly_chart(fig_sent, use_container_width=True)
            else:
                st.info("No text notes found in current filter selections to run sentiment analysis.")

            st.divider()
            
            # Visual Tabs
            tab1, tab2, tab3 = st.tabs(["Parameter Rankings", "Department Matrix", "Submitted Notes & Evidence"])
            
            with tab1:
                st.markdown("### Mean Ratings by Institutional Category")
                mean_scores = filtered_df[rating_cols].mean().reset_index()
                mean_scores.columns = ['Category', 'Average_Rating']
                mean_scores['Category'] = mean_scores['Category'].str.replace('_', ' ').str.title()
                mean_scores = mean_scores.sort_values(by='Average_Rating', ascending=True)
                
                fig_bar = px.bar(mean_scores, x='Average_Rating', y='Category', orientation='h',
                                 text='Average_Rating', color='Average_Rating', color_continuous_scale='Blues',
                                 template='plotly_white')
                fig_bar.update_traces(texttemplate='%{text:.2f}', textposition='outside')
                fig_bar.update_layout(xaxis_range=[0, 5.5])
                st.plotly_chart(fig_bar, use_container_width=True)
                
            with tab2:
                st.markdown("### Department Performance Heatmap Matrix")
                dept_summary = filtered_df.groupby('department')[rating_cols].mean()
                dept_summary.columns = [col.replace('_', ' ').title() for col in dept_summary.columns]
                
                fig_heat = px.imshow(dept_summary, text_auto='.2f', color_continuous_scale='Blues',
                                     template='plotly_white')
                st.plotly_chart(fig_heat, use_container_width=True)
                
            with tab3:
                st.markdown("### Student-Submitted Specific Notes & Evidence Logs")
                note_cols = ['student_id', 'department', 'teaching_note', 'infrastructure_note', 'laboratories_note', 'library_note', 'curriculum_note', 'extracurricular_note', 'image_name']
                notes_df = filtered_df[[c for c in note_cols if c in filtered_df.columns]].copy()
                notes_df.columns = [c.replace('_note', '').replace('_', ' ').title() for c in notes_df.columns]
                st.dataframe(notes_df, use_container_width=True)