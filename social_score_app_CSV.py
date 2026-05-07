import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Configure page
st.set_page_config(
    page_title="Social Score Card - CSV Processor",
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
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        color: white;
        margin: 1rem 0;
    }
    .score-value {
        font-size: 2.5rem;
        font-weight: bold;
        margin: 0;
    }
    .score-label {
        font-size: 1rem;
        margin-top: 0.5rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #2E86AB;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def safe_numeric_convert(value, default=0):
    """Safely convert value to numeric, return default if conversion fails"""
    if pd.isna(value):
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def calculate_income_tax_score(monthly_income):
    """Calculate income tax contribution score (max 30 points)"""
    monthly_income = safe_numeric_convert(monthly_income, 0)
    
    if monthly_income <= 0:
        return 0, 0, 0
        
    if monthly_income >= 120000:
        tax_rate = 0.10
    else:
        tax_rate = 0.05
    
    monthly_tax = monthly_income * tax_rate
    annual_tax = monthly_tax * 12
    
    # Scale score based on tax contribution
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

def parse_ott_subscriptions(ott_string):
    """Parse OTT subscriptions from string"""
    if pd.isna(ott_string) or ott_string == '':
        return []
    
    # Handle different formats: "Netflix,Prime" or "Netflix, Amazon Prime" etc.
    ott_string = str(ott_string).strip()
    subscriptions = [sub.strip() for sub in ott_string.split(',')]
    
    # Normalize subscription names
    normalized = []
    for sub in subscriptions:
        sub_lower = sub.lower()
        if 'netflix' in sub_lower:
            normalized.append('Netflix')
        elif 'prime' in sub_lower or 'amazon' in sub_lower:
            normalized.append('Amazon Prime')
        elif 'hotstar' in sub_lower or 'disney' in sub_lower:
            normalized.append('Disney+ Hotstar')
        elif sub.strip() != '':
            normalized.append('Others')
    
    return list(set(normalized))  # Remove duplicates

def calculate_ott_score(subscriptions):
    """Calculate OTT subscription score (max 20 points)"""
    if not subscriptions:
        return 0
        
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
    if pd.isna(community_class):
        return 5
        
    community_class = str(community_class).strip().lower()
    
    if 'first' in community_class:
        return 15
    elif 'middle' in community_class:
        return 10
    else:
        return 5

def calculate_weather_location_score(district, weather_prone=None):
    """Calculate weather & district conditions score (max 10 points)"""
    if pd.isna(district):
        district = "Unknown"
    
    district = str(district).strip().lower()
    
    # High-risk districts (flood/storm prone)
    high_risk_districts = ['kanyakumari', 'chennai', 'cuddalore', 'nagapattinam', 'thanjavur']
    
    base_score = 10
    
    # Check if district is in high-risk list
    for risk_district in high_risk_districts:
        if risk_district in district:
            base_score -= 3
            break
    
    # Check weather prone flag if available
    if weather_prone is not None and not pd.isna(weather_prone):
        if str(weather_prone).lower() in ['yes', 'true', '1', 'y']:
            base_score -= 2
    
    return max(base_score, 2)

def calculate_bio_data_score(age, education, occupation, dependents):
    """Calculate bio data score (max 10 points)"""
    score = 0
    
    # Age scoring - safely convert to numeric
    age = safe_numeric_convert(age, 30)
    
    if 25 <= age <= 45:
        score += 3
    elif 18 <= age <= 55:
        score += 2
    else:
        score += 1
    
    # Education scoring
    if pd.isna(education):
        education = "Graduate"
    
    education = str(education).strip().lower()
    if 'post' in education or 'master' in education or 'phd' in education:
        score += 3
    elif 'graduate' in education or 'bachelor' in education:
        score += 2.5
    elif 'higher secondary' in education or '12th' in education:
        score += 2
    elif 'secondary' in education or '10th' in education:
        score += 1.5
    else:
        score += 1
    
    # Occupation scoring
    if pd.isna(occupation):
        occupation = "Private Employee"
    
    occupation = str(occupation).strip().lower()
    if 'government' in occupation:
        score += 3
    elif 'business' in occupation or 'owner' in occupation:
        score += 2.5
    elif 'professional' in occupation or 'engineer' in occupation or 'doctor' in occupation:
        score += 3
    elif 'private' in occupation or 'employee' in occupation:
        score += 2.5
    elif 'student' in occupation:
        score += 1.5
    elif 'retired' in occupation:
        score += 1
    else:
        score += 0.5
    
    # Dependents impact - safely convert to numeric
    dependents = safe_numeric_convert(dependents, 2)
    
    if dependents <= 2:
        score += 1
    elif dependents <= 4:
        score += 0.5
    
    return min(score, 10)

def calculate_location_history_score(metro_visits, rural_time):
    """Calculate location history score (max 10 points)"""
    metro_visits = safe_numeric_convert(metro_visits, 0)
    rural_time = safe_numeric_convert(rural_time, 30)
    
    score = 5  # Base score
    
    # Metro visits increase score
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
    avg_call_duration = safe_numeric_convert(avg_call_duration, 15)
    business_contacts = safe_numeric_convert(business_contacts, 10)
    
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

def process_csv_data(df):
    """Process the entire CSV and calculate scores for all rows"""
    results = []
    
    for index, row in df.iterrows():
        try:
            # Extract data with fallbacks and safe conversion
            monthly_income = safe_numeric_convert(
                row.get('monthly_income', row.get('income', 50000)), 50000
            )
            
            # Handle OTT subscriptions
            ott_raw = row.get('ott_subscriptions', row.get('subscriptions', ''))
            ott_subscriptions = parse_ott_subscriptions(ott_raw)
            
            community_class = row.get('community_class', row.get('community', 'Middle-class'))
            district = row.get('district', row.get('location', 'Coimbatore'))
            weather_prone = row.get('weather_prone', row.get('weather_risk', False))
            
            age = safe_numeric_convert(row.get('age', 30), 30)
            education = row.get('education', 'Graduate')
            occupation = row.get('occupation', 'Private Employee')
            dependents = safe_numeric_convert(row.get('dependents', 2), 2)
            
            metro_visits = safe_numeric_convert(
                row.get('metro_visits', row.get('metro_city_visits', 3)), 3
            )
            rural_time = safe_numeric_convert(
                row.get('rural_time', row.get('rural_percentage', 30)), 30
            )
            
            avg_call_duration = safe_numeric_convert(
                row.get('avg_call_duration', row.get('call_duration', 15)), 15
            )
            business_contacts = safe_numeric_convert(
                row.get('business_contacts', row.get('contacts', 25)), 25
            )
            
            # Calculate scores
            tax_score, monthly_tax, annual_tax = calculate_income_tax_score(monthly_income)
            ott_score = calculate_ott_score(ott_subscriptions)
            community_score = calculate_community_score(community_class)
            weather_score = calculate_weather_location_score(district, weather_prone)
            bio_score = calculate_bio_data_score(age, education, occupation, dependents)
            location_score = calculate_location_history_score(metro_visits, rural_time)
            contact_score = calculate_contact_score(avg_call_duration, business_contacts)
            
            total_score = tax_score + ott_score + community_score + weather_score + bio_score + location_score + contact_score
            
            # Determine grade
            if total_score >= 80:
                grade = "Excellent"
            elif total_score >= 60:
                grade = "Good"
            elif total_score >= 40:
                grade = "Average"
            else:
                grade = "Needs Improvement"
            
            results.append({
                'Row_Index': index + 1,
                'Total_Score': round(total_score, 1),
                'Grade': grade,
                'Tax_Score': round(tax_score, 1),
                'OTT_Score': round(ott_score, 1),
                'Community_Score': round(community_score, 1),
                'Weather_Score': round(weather_score, 1),
                'Bio_Score': round(bio_score, 1),
                'Location_Score': round(location_score, 1),
                'Contact_Score': round(contact_score, 1),
                'Monthly_Income': round(monthly_income, 2),
                'Annual_Tax': round(annual_tax, 2),
                'OTT_Subscriptions': ', '.join(ott_subscriptions) if ott_subscriptions else 'None',
                'District': str(district),
                'Age': int(age),
                'Education': str(education),
                'Occupation': str(occupation)
            })
            
        except Exception as e:
            st.warning(f"Error processing row {index + 1}: {str(e)}. Skipping this row.")
            continue
    
    return pd.DataFrame(results)

def display_summary_stats(results_df):
    """Display summary statistics"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_score = results_df['Total_Score'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <h4>Average Score</h4>
            <h2 style="color: #2E86AB; margin: 0;">{avg_score:.1f}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        max_score = results_df['Total_Score'].max()
        st.markdown(f"""
        <div class="metric-card">
            <h4>Highest Score</h4>
            <h2 style="color: #28a745; margin: 0;">{max_score:.1f}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        min_score = results_df['Total_Score'].min()
        st.markdown(f"""
        <div class="metric-card">
            <h4>Lowest Score</h4>
            <h2 style="color: #dc3545; margin: 0;">{min_score:.1f}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        excellent_count = len(results_df[results_df['Grade'] == 'Excellent'])
        st.markdown(f"""
        <div class="metric-card">
            <h4>Excellent Scores</h4>
            <h2 style="color: #ffc107; margin: 0;">{excellent_count}</h2>
        </div>
        """, unsafe_allow_html=True)

def main():
    st.markdown('<h1 class="main-header">📊 Social Score Card - CSV Processor</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    Upload your CSV file with participant data to calculate Social Scores for all entries.
    
    **Expected CSV Columns** (flexible column names supported):
    - `monthly_income` or `income` - Monthly income in INR
    - `ott_subscriptions` or `subscriptions` - Comma-separated OTT platforms
    - `community_class` or `community` - First-class/Middle-class/Others
    - `district` or `location` - District name
    - `weather_prone` or `weather_risk` - Yes/No or True/False
    - `age` - Age in years
    - `education` - Education level
    - `occupation` - Job/profession
    - `dependents` - Number of dependents
    - `metro_visits` or `metro_city_visits` - Metro city visits (past 6 months)
    - `rural_time` or `rural_percentage` - Rural area time percentage
    - `avg_call_duration` or `call_duration` - Average call duration in minutes
    - `business_contacts` or `contacts` - Number of business contacts
    """)
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type="csv",
        help="Upload your CSV file with participant data"
    )
    
    if uploaded_file is not None:
        try:
            # Read CSV
            df = pd.read_csv(uploaded_file)
            
            st.success(f"✅ Successfully loaded CSV with {len(df)} records and {len(df.columns)} columns")
            
            # Display column information
            with st.expander("📋 View CSV Columns & Sample Data"):
                st.write("**Available Columns:**")
                st.write(list(df.columns))
                st.write("**Sample Data (first 5 rows):**")
                st.dataframe(df.head(), use_container_width=True)
            
            # Process data button
            if st.button("🚀 Calculate Social Scores for All Records", type="primary"):
                with st.spinner("Processing CSV data and calculating scores..."):
                    # Process all records
                    results_df = process_csv_data(df)
                
                st.success(f"✅ Successfully processed {len(results_df)} records!")
                
                # Display summary statistics
                st.subheader("📈 Summary Statistics")
                display_summary_stats(results_df)
                
                # Main results section
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    # Results table
                    st.subheader("📋 Detailed Results")
                    
                    # Display options
                    display_cols = st.multiselect(
                        "Select columns to display:",
                        results_df.columns.tolist(),
                        default=['Row_Index', 'Total_Score', 'Grade', 'Tax_Score', 'OTT_Score', 
                                'Community_Score', 'Weather_Score', 'Bio_Score', 'Location_Score', 'Contact_Score']
                    )
                    
                    if display_cols:
                        filtered_df = results_df[display_cols]
                        st.dataframe(filtered_df, use_container_width=True, hide_index=True)
                
                with col2:
                    # Score distribution
                    st.subheader("📊 Score Distribution")
                    
                    # Grade distribution pie chart
                    grade_counts = results_df['Grade'].value_counts()
                    fig_pie = px.pie(
                        values=grade_counts.values,
                        names=grade_counts.index,
                        title="Grade Distribution",
                        color_discrete_sequence=['#28a745', '#ffc107', '#fd7e14', '#dc3545']
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                    
                    # Score histogram
                    fig_hist = px.histogram(
                        results_df,
                        x='Total_Score',
                        nbins=20,
                        title="Score Distribution",
                        color_discrete_sequence=['#2E86AB']
                    )
                    fig_hist.update_layout(
                        xaxis_title="Social Score",
                        yaxis_title="Count"
                    )
                    st.plotly_chart(fig_hist, use_container_width=True)
                
                # Parameter analysis
                st.subheader("🔍 Parameter Analysis")
                
                # Calculate average scores by parameter
                param_averages = {
                    'Tax Contribution': results_df['Tax_Score'].mean(),
                    'OTT Subscriptions': results_df['OTT_Score'].mean(),
                    'Community Class': results_df['Community_Score'].mean(),
                    'Weather & District': results_df['Weather_Score'].mean(),
                    'Bio Data': results_df['Bio_Score'].mean(),
                    'Location History': results_df['Location_Score'].mean(),
                    'Contact & Communication': results_df['Contact_Score'].mean()
                }
                
                param_df = pd.DataFrame(list(param_averages.items()), columns=['Parameter', 'Average_Score'])
                
                fig_param = px.bar(
                    param_df,
                    x='Parameter',
                    y='Average_Score',
                    title="Average Scores by Parameter",
                    color='Average_Score',
                    color_continuous_scale='Viridis'
                )
                fig_param.update_layout(
                    xaxis_tickangle=-45,
                    height=400
                )
                st.plotly_chart(fig_param, use_container_width=True)
                
                # Top performers
                st.subheader("🏆 Top Performers")
                top_performers = results_df.nlargest(5, 'Total_Score')[['Row_Index', 'Total_Score', 'Grade', 'Monthly_Income', 'District']]
                st.dataframe(top_performers, use_container_width=True, hide_index=True)
                
                # Export processed data
                st.subheader("📤 Export Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Download full results
                    csv = results_df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Full Results (CSV)",
                        data=csv,
                        file_name=f"social_score_results_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                
                with col2:
                    # Download summary report
                    summary_data = {
                        'Metric': ['Total Records', 'Average Score', 'Highest Score', 'Lowest Score', 'Excellent Grades', 'Good Grades', 'Average Grades', 'Needs Improvement'],
                        'Value': [
                            len(results_df),
                            f"{results_df['Total_Score'].mean():.1f}",
                            f"{results_df['Total_Score'].max():.1f}",
                            f"{results_df['Total_Score'].min():.1f}",
                            len(results_df[results_df['Grade'] == 'Excellent']),
                            len(results_df[results_df['Grade'] == 'Good']),
                            len(results_df[results_df['Grade'] == 'Average']),
                            len(results_df[results_df['Grade'] == 'Needs Improvement'])
                        ]
                    }
                    summary_df = pd.DataFrame(summary_data)
                    summary_csv = summary_df.to_csv(index=False)
                    
                    st.download_button(
                        label="📊 Download Summary Report (CSV)",
                        data=summary_csv,
                        file_name=f"social_score_summary_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                
                # Individual record viewer
                st.subheader("🔍 Individual Record Analysis")
                selected_row = st.selectbox(
                    "Select a row to view detailed analysis:",
                    options=results_df['Row_Index'].tolist(),
                    format_func=lambda x: f"Row {x} (Score: {results_df[results_df['Row_Index']==x]['Total_Score'].iloc[0]})"
                )
                
                if selected_row:
                    selected_data = results_df[results_df['Row_Index'] == selected_row].iloc[0]
                    
                    col1, col2 = st.columns([1, 1])
                    
                    with col1:
                        st.markdown(f"""
                        **Individual Score Breakdown for Row {selected_row}:**
                        - **Total Score:** {selected_data['Total_Score']}/100 ({selected_data['Grade']})
                        - **Tax Contribution:** {selected_data['Tax_Score']}/30
                        - **OTT Subscriptions:** {selected_data['OTT_Score']}/20
                        - **Community Class:** {selected_data['Community_Score']}/15
                        - **Weather & District:** {selected_data['Weather_Score']}/10
                        - **Bio Data:** {selected_data['Bio_Score']}/10
                        - **Location History:** {selected_data['Location_Score']}/10
                        - **Contact & Communication:** {selected_data['Contact_Score']}/5
                        """)
                    
                    with col2:
                        # Individual radar chart
                        categories = ['Tax', 'OTT', 'Community', 'Weather', 'Bio Data', 'Location', 'Contact']
                        values = [
                            (selected_data['Tax_Score']/30)*100,
                            (selected_data['OTT_Score']/20)*100,
                            (selected_data['Community_Score']/15)*100,
                            (selected_data['Weather_Score']/10)*100,
                            (selected_data['Bio_Score']/10)*100,
                            (selected_data['Location_Score']/10)*100,
                            (selected_data['Contact_Score']/5)*100
                        ]
                        
                        fig_radar = go.Figure()
                        fig_radar.add_trace(go.Scatterpolar(
                            r=values,
                            theta=categories,
                            fill='toself',
                            name=f'Row {selected_row}'
                        ))
                        fig_radar.update_layout(
                            polar=dict(
                                radialaxis=dict(
                                    visible=True,
                                    range=[0, 100]
                                )),
                            showlegend=False,
                            title=f"Performance Profile - Row {selected_row}",
                            height=400
                        )
                        st.plotly_chart(fig_radar, use_container_width=True)
        
        except Exception as e:
            st.error(f"Error processing CSV file: {str(e)}")
            st.info("Please ensure your CSV has the required columns. Check the expected format above.")
    
    else:
        # Sample CSV format
        st.info("👆 Upload your CSV file to get started!")
        
        st.subheader("📝 Sample CSV Format")
        
        sample_data = pd.DataFrame({
            'monthly_income': [75000, 150000, 45000, 200000],
            'ott_subscriptions': ['Netflix,Amazon Prime', 'Netflix', 'Hotstar', 'Netflix,Prime,Hotstar'],
            'community_class': ['Middle-class', 'First-class', 'Others', 'First-class'],
            'district': ['Coimbatore', 'Chennai', 'Kanyakumari', 'Madurai'],
            'weather_prone': [False, True, True, False],
            'age': [32, 28, 45, 35],
            'education': ['Graduate', 'Post Graduate', 'Higher Secondary', 'Post Graduate'],
            'occupation': ['Private Employee', 'Government Employee', 'Business Owner', 'Professional'],
            'dependents': [2, 1, 4, 2],
            'metro_visits': [5, 8, 2, 12],
            'rural_time': [20, 10, 70, 15],
            'avg_call_duration': [15, 12, 25, 18],
            'business_contacts': [30, 45, 15, 60]
        })
        
        st.dataframe(sample_data, use_container_width=True, hide_index=True)
        
        # Download sample CSV
        sample_csv = sample_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Sample CSV Template",
            data=sample_csv,
            file_name="social_score_template.csv",
            mime="text/csv"
        )
        
        # Column mapping guide
        st.subheader("🗂️ Column Mapping Guide")
        mapping_info = pd.DataFrame({
            'Required Data': [
                'Monthly Income', 'OTT Subscriptions', 'Community Class', 'District',
                'Weather Risk', 'Age', 'Education', 'Occupation', 'Dependents',
                'Metro Visits', 'Rural Time %', 'Avg Call Duration', 'Business Contacts'
            ],
            'Possible Column Names': [
                'monthly_income, income',
                'ott_subscriptions, subscriptions',
                'community_class, community',
                'district, location',
                'weather_prone, weather_risk',
                'age',
                'education',
                'occupation',
                'dependents',
                'metro_visits, metro_city_visits',
                'rural_time, rural_percentage',
                'avg_call_duration, call_duration',
                'business_contacts, contacts'
            ],
            'Format/Example': [
                '50000, 120000',
                'Netflix,Amazon Prime',
                'First-class, Middle-class',
                'Chennai, Coimbatore',
                'Yes/No, True/False',
                '30, 45',
                'Graduate, Post Graduate',
                'Private Employee',
                '2, 3',
                '5, 10',
                '30, 50',
                '15, 25',
                '30, 50'
            ]
        })
        
        st.dataframe(mapping_info, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()