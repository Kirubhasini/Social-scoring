import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Configure page
st.set_page_config(
    page_title="Social Score Card",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #2E86AB;
        margin-bottom: 2rem;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        color: white;
        margin: 1rem 0;
    }
    .score-value {
        font-size: 3rem;
        font-weight: bold;
        margin: 0;
    }
    .score-label {
        font-size: 1.2rem;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

def calculate_income_tax_score(monthly_income):
    """Calculate income tax contribution score (max 30 points)"""
    if monthly_income >= 120000:
        tax_rate = 0.10
        base_score = 30
    else:
        tax_rate = 0.05
        base_score = 20
    
    monthly_tax = monthly_income * tax_rate
    annual_tax = monthly_tax * 12
    
    # Scale score based on tax contribution
    # Higher tax contribution = higher score
    if annual_tax >= 500000:
        score = 30
    elif annual_tax >= 200000:
        score = 25
    elif annual_tax >= 100000:
        score = 20
    elif annual_tax >= 50000:
        score = 15
    else:
        score = max(5, int(annual_tax / 10000))
    
    return min(score, 30), monthly_tax, annual_tax

def calculate_ott_score(subscriptions):
    """Calculate OTT subscription score (max 20 points)"""
    weights = {
        'Netflix': 10,
        'Amazon Prime': 7,
        'Disney+ Hotstar': 5,
        'Others': 3
    }
    
    total_score = sum(weights.get(sub, 0) for sub in subscriptions)
    return min(total_score, 20)

def calculate_community_score(community_class):
    """Calculate community score (max 15 points)"""
    scores = {
        'First-class': 15,
        'Middle-class': 10,
        'Others': 5
    }
    return scores.get(community_class, 5)

def calculate_weather_location_score(district, weather_prone):
    """Calculate weather & district conditions score (max 10 points)"""
    # High-risk districts (flood/storm prone)
    high_risk_districts = ['Kanyakumari', 'Chennai', 'Cuddalore', 'Nagapattinam', 'Thanjavur']
    
    base_score = 10
    
    if district in high_risk_districts:
        base_score -= 3
    
    if weather_prone:
        base_score -= 2
    
    return max(base_score, 2)

def calculate_bio_data_score(age, education, occupation, dependents):
    """Calculate bio data score (max 10 points)"""
    score = 0
    
    # Age scoring (ideal working age)
    if 25 <= age <= 45:
        score += 3
    elif 18 <= age <= 55:
        score += 2
    else:
        score += 1
    
    # Education scoring
    education_scores = {
        'Post Graduate': 3,
        'Graduate': 2.5,
        'Higher Secondary': 2,
        'Secondary': 1.5,
        'Primary': 1
    }
    score += education_scores.get(education, 1)
    
    # Occupation scoring
    occupation_scores = {
        'Government Employee': 3,
        'Private Employee': 2.5,
        'Business Owner': 2.5,
        'Professional': 3,
        'Student': 1.5,
        'Retired': 1,
        'Unemployed': 0.5
    }
    score += occupation_scores.get(occupation, 1)
    
    # Dependents impact (fewer dependents = higher score)
    if dependents <= 2:
        score += 1
    elif dependents <= 4:
        score += 0.5
    
    return min(score, 10)

def calculate_location_history_score(metro_visits, rural_time):
    """Calculate location history score (max 10 points)"""
    score = 5  # Base score
    
    # Metro visits increase score (higher exposure/connectivity)
    if metro_visits >= 10:
        score += 4
    elif metro_visits >= 5:
        score += 3
    elif metro_visits >= 2:
        score += 2
    elif metro_visits >= 1:
        score += 1
    
    # Rural time decreases score
    if rural_time >= 80:
        score -= 3
    elif rural_time >= 60:
        score -= 2
    elif rural_time >= 40:
        score -= 1
    
    return max(min(score, 10), 1)

def calculate_contact_score(avg_call_duration, business_contacts):
    """Calculate contact & call duration score (max 5 points)"""
    score = 0
    
    # Ideal business call duration is 10-20 minutes
    if 10 <= avg_call_duration <= 20:
        score += 3
    elif 5 <= avg_call_duration <= 30:
        score += 2
    elif avg_call_duration > 60:
        score += 0.5  # Penalty for too long calls
    else:
        score += 1
    
    # Business contacts boost
    if business_contacts >= 50:
        score += 2
    elif business_contacts >= 20:
        score += 1.5
    elif business_contacts >= 10:
        score += 1
    else:
        score += 0.5
    
    return min(score, 5)

def main():
    st.markdown('<h1 class="main-header"> Social Score Card Calculator</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar for inputs
    st.sidebar.header("Input Parameters")
    st.sidebar.markdown("Fill in all the details to calculate your Social Score")
    
    # 1. Income Tax Section
    st.sidebar.subheader(" Income Tax")
    monthly_income = st.sidebar.number_input(
        "Monthly Income (₹)", 
        min_value=0, 
        max_value=1000000, 
        value=50000, 
        step=5000,
        help="Enter your monthly income in INR"
    )
    
    # 2. OTT Subscriptions
    st.sidebar.subheader(" OTT Subscriptions")
    ott_options = ['Netflix', 'Amazon Prime', 'Disney+ Hotstar', 'Others']
    selected_ott = st.sidebar.multiselect(
        "Select your active subscriptions",
        ott_options,
        help="Select all OTT platforms you subscribe to"
    )
    
    # 3. Community Class
    st.sidebar.subheader(" Community (Sattam Ozhungu)")
    community_class = st.sidebar.selectbox(
        "Community Class",
        ['First-class', 'Middle-class', 'Others'],
        help="Select your community classification"
    )
    
    # 4. Weather & District
    st.sidebar.subheader(" Location & Weather")
    district = st.sidebar.selectbox(
        "District",
        ['Kanyakumari', 'Chennai', 'Coimbatore', 'Madurai', 'Trichy', 'Salem', 'Cuddalore', 
         'Nagapattinam', 'Thanjavur', 'Erode', 'Tirunelveli', 'Other Tamil Nadu District'],
        help="Select your district"
    )
    
    weather_prone = st.sidebar.checkbox(
        "Area prone to natural disasters?",
        help="Check if your area is frequently affected by floods/storms"
    )
    
    # 5. Bio Data
    st.sidebar.subheader(" Personal Information")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        age = st.number_input("Age", min_value=18, max_value=100, value=30)
    with col2:
        gender = st.selectbox("Gender", ['Male', 'Female', 'Other'])
    
    education = st.sidebar.selectbox(
        "Education Level",
        ['Primary', 'Secondary', 'Higher Secondary', 'Graduate', 'Post Graduate'],
        index=3
    )
    
    occupation = st.sidebar.selectbox(
        "Occupation",
        ['Government Employee', 'Private Employee', 'Business Owner', 'Professional', 
         'Student', 'Retired', 'Unemployed'],
        index=1
    )
    
    dependents = st.sidebar.number_input(
        "Number of Dependents", 
        min_value=0, 
        max_value=10, 
        value=2,
        help="Family members dependent on your income"
    )
    
    # 6. Location History
    st.sidebar.subheader(" Location History (Past 6 months)")
    metro_visits = st.sidebar.slider(
        "Metro City Visits", 
        min_value=0, 
        max_value=20, 
        value=3,
        help="Number of visits to metro cities in past 6 months"
    )
    
    rural_time = st.sidebar.slider(
        "Rural Area Time (%)", 
        min_value=0, 
        max_value=100, 
        value=30,
        help="Percentage of time spent in rural/backward areas"
    )
    
    # 7. Contact & Call Duration
    st.sidebar.subheader(" Communication Pattern")
    avg_call_duration = st.sidebar.slider(
        "Average Business Call Duration (minutes)", 
        min_value=1, 
        max_value=120, 
        value=15,
        help="Average duration of business-related calls"
    )
    
    business_contacts = st.sidebar.number_input(
        "Number of Business Contacts", 
        min_value=0, 
        max_value=200, 
        value=25,
        help="Number of active business contacts"
    )
    
    # Calculate scores
    if st.sidebar.button("Calculate Social Score", type="primary"):
        # Calculate individual scores
        tax_score, monthly_tax, annual_tax = calculate_income_tax_score(monthly_income)
        ott_score = calculate_ott_score(selected_ott)
        community_score = calculate_community_score(community_class)
        weather_score = calculate_weather_location_score(district, weather_prone)
        bio_score = calculate_bio_data_score(age, education, occupation, dependents)
        location_score = calculate_location_history_score(metro_visits, rural_time)
        contact_score = calculate_contact_score(avg_call_duration, business_contacts)
        
        # Total score
        total_score = tax_score + ott_score + community_score + weather_score + bio_score + location_score + contact_score
        
        # Main content area
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Display total score
            if total_score >= 80:
                score_color = "#28a745"
                score_grade = "Excellent"
            elif total_score >= 60:
                score_color = "#ffc107"
                score_grade = "Good"
            elif total_score >= 40:
                score_color = "#fd7e14"
                score_grade = "Average"
            else:
                score_color = "#dc3545"
                score_grade = "Needs Improvement"
            
            st.markdown(f"""
            <div class="score-card">
                <h2 class="score-value">{total_score:.1f}/100</h2>
                <p class="score-label">Social Score - {score_grade}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Progress bar
            st.progress(total_score / 100)
            
            # Detailed breakdown table
            st.subheader("Score Breakdown")
            
            breakdown_data = {
                'Parameter': [
                    'Income Tax Contribution',
                    'OTT Subscriptions',
                    'Community Class',
                    'Weather & District',
                    'Bio Data',
                    'Location History',
                    'Contact & Communication'
                ],
                'Score': [tax_score, ott_score, community_score, weather_score, 
                         bio_score, location_score, contact_score],
                'Max Score': [30, 20, 15, 10, 10, 10, 5],
                'Percentage': [
                    f"{(tax_score/30)*100:.1f}%",
                    f"{(ott_score/20)*100:.1f}%",
                    f"{(community_score/15)*100:.1f}%",
                    f"{(weather_score/10)*100:.1f}%",
                    f"{(bio_score/10)*100:.1f}%",
                    f"{(location_score/10)*100:.1f}%",
                    f"{(contact_score/5)*100:.1f}%"
                ]
            }
            
            df_breakdown = pd.DataFrame(breakdown_data)
            st.dataframe(df_breakdown, use_container_width=True, hide_index=True)
            
            # Detailed analysis
            st.subheader(" Detailed Analysis")
            
            with st.expander("Income Tax Analysis"):
                tax_rate = 10 if monthly_income >= 120000 else 5
                st.write(f"**Monthly Income:** ₹{monthly_income:,}")
                st.write(f"**Tax Rate:** {tax_rate}%")
                st.write(f"**Monthly Tax:** ₹{monthly_tax:,.2f}")
                st.write(f"**Annual Tax:** ₹{annual_tax:,.2f}")
                st.write(f"**Score:** {tax_score}/30 points")
            
            with st.expander("OTT Subscription Analysis"):
                st.write(f"**Selected Subscriptions:** {', '.join(selected_ott) if selected_ott else 'None'}")
                if selected_ott:
                    for sub in selected_ott:
                        weights = {'Netflix': 10, 'Amazon Prime': 7, 'Disney+ Hotstar': 5, 'Others': 3}
                        st.write(f"- {sub}: +{weights.get(sub, 0)} points")
                st.write(f"**Score:** {ott_score}/20 points")
            
            with st.expander("Community Analysis"):
                st.write(f"**Community Class:** {community_class}")
                st.write(f"**Score:** {community_score}/15 points")
            
            with st.expander("Location & Weather Analysis"):
                st.write(f"**District:** {district}")
                st.write(f"**Weather Risk Area:** {'Yes' if weather_prone else 'No'}")
                st.write(f"**Score:** {weather_score}/10 points")
                
        with col2:
            # Score visualization
            st.subheader("Score Visualization")
            
            # Gauge chart for total score
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = total_score,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Social Score"},
                delta = {'reference': 50},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': score_color},
                    'steps': [
                        {'range': [0, 40], 'color': "lightgray"},
                        {'range': [40, 60], 'color': "gray"},
                        {'range': [60, 80], 'color': "lightblue"},
                        {'range': [80, 100], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            fig_gauge.update_layout(height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            # Bar chart for breakdown
            fig_bar = px.bar(
                df_breakdown, 
                x='Parameter', 
                y='Score',
                title="Score by Parameter",
                color='Score',
                color_continuous_scale='Viridis'
            )
            fig_bar.update_layout(
                xaxis_tickangle=-45,
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_bar, use_container_width=True)
            
            # Radar chart
            categories = ['Tax', 'OTT', 'Community', 'Weather', 'Bio Data', 'Location', 'Contact']
            values = [
                (tax_score/30)*100, 
                (ott_score/20)*100, 
                (community_score/15)*100,
                (weather_score/10)*100, 
                (bio_score/10)*100, 
                (location_score/10)*100, 
                (contact_score/5)*100
            ]
            
            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name='Social Score'
            ))
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )),
                showlegend=False,
                title="Performance Radar",
                height=300
            )
            st.plotly_chart(fig_radar, use_container_width=True)
        
        # Recommendations
        st.subheader(" Recommendations for Improvement")
        
        recommendations = []
        
        if tax_score < 20:
            recommendations.append(" Consider increasing your income to contribute more in taxes and boost your tax score.")
        
        if ott_score < 15:
            recommendations.append(" Consider subscribing to premium OTT platforms like Netflix or Amazon Prime.")
        
        if weather_score < 8:
            recommendations.append(" Consider relocating to a more stable district or prepare better for natural disasters.")
        
        if bio_score < 7:
            recommendations.append(" Enhance your education level or consider career advancement opportunities.")
        
        if location_score < 7:
            recommendations.append(" Increase visits to metro cities to improve connectivity and exposure.")
        
        if contact_score < 3:
            recommendations.append(" Optimize your business communication - aim for 10-20 minute calls and expand your business network.")
        
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                st.write(f"{i}. {rec}")
        else:
            st.success("🎉 Excellent! Your social score is well-balanced across all parameters.")
        
        # Export option
        st.subheader("📤 Export Results")
        
        if st.button("Generate Detailed Report"):
            report_data = {
                'Parameter': breakdown_data['Parameter'],
                'Score': breakdown_data['Score'],
                'Max_Score': breakdown_data['Max Score'],
                'Details': [
                    f"Income: ₹{monthly_income:,}, Tax: ₹{annual_tax:,.2f}/year",
                    f"Subscriptions: {', '.join(selected_ott) if selected_ott else 'None'}",
                    f"Class: {community_class}",
                    f"District: {district}, Weather Risk: {'Yes' if weather_prone else 'No'}",
                    f"Age: {age}, Education: {education}, Occupation: {occupation}",
                    f"Metro visits: {metro_visits}, Rural time: {rural_time}%",
                    f"Avg call: {avg_call_duration}min, Contacts: {business_contacts}"
                ]
            }
            
            report_df = pd.DataFrame(report_data)
            csv = report_df.to_csv(index=False)
            
            st.download_button(
                label="Download Report as CSV",
                data=csv,
                file_name=f"social_score_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    else:
        # Welcome message
        st.info(" Please fill in all the parameters in the sidebar and click 'Calculate Social Score' to see your results.")
        
        # Sample visualization
        st.subheader(" About Social Score Card")
        
        st.markdown("""
        The Social Score Card evaluates your social contribution and connectivity based on seven key parameters:
        
        ** Scoring Parameters:**
        - **Income Tax (30 pts):** Your tax contribution to society
        - **OTT Subscriptions (20 pts):** Digital engagement level
        - **Community Class (15 pts):** Social classification
        - **Weather & District (10 pts):** Geographic stability factors
        - **Bio Data (10 pts):** Personal profile strength
        - **Location History (10 pts):** Geographic exposure and mobility
        - **Contact & Communication (5 pts):** Business networking efficiency
        
        ** Total Score Range:** 0-100 points
        - **80-100:** Excellent social standing
        - **60-79:** Good social engagement
        - **40-59:** Average social presence
        - **Below 40:** Needs improvement
        """)
        
        # Sample score distribution
        sample_data = pd.DataFrame({
            'Score Range': ['0-39', '40-59', '60-79', '80-100'],
            'Count': [15, 35, 35, 15],
            'Grade': ['Needs Improvement', 'Average', 'Good', 'Excellent']
        })
        
        fig_sample = px.pie(
            sample_data, 
            values='Count', 
            names='Grade', 
            title="Sample Score Distribution",
            color_discrete_sequence=['#dc3545', '#fd7e14', '#ffc107', '#28a745']
        )
        st.plotly_chart(fig_sample, use_container_width=True)

if __name__ == "__main__":
    main()