import streamlit as st
import pandas as pd
import plotly.express as px
from log_parser import parse_log_file
from geo_locator import GeoLocator
import io

# Set page config for a wider layout
st.set_page_config(page_title="IP Log Analyzer", page_icon="🛡️", layout="wide")

# Custom CSS for better aesthetics
st.markdown("""
<style>
    .stApp {
        background-color: #f8f9fa;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-label {
        font-size: 1rem;
        color: #6c757d;
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ IP Log Analyzer")
st.markdown("Upload your Apache or Nginx access logs to visualize traffic, identify top visitors, and map their geographical origins.")

# Initialize Geolocator in session state so cache persists across reruns
if 'locator' not in st.session_state:
    st.session_state.locator = GeoLocator()

uploaded_file = st.file_uploader("Choose a log file", type=["log", "txt"])

if uploaded_file is not None:
    # Read and parse the file
    with st.spinner('Parsing log file...'):
        file_bytes = uploaded_file.getvalue()
        df = parse_log_file(file_bytes)
        
    if df.empty:
        st.error("No valid log entries found. Please ensure it's a standard Apache/Nginx format.")
    else:
        st.success(f"Successfully parsed {len(df)} log entries!")
        
        # --- Metrics Section ---
        st.header("📊 Key Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        total_requests = len(df)
        unique_ips = df['ip'].nunique()
        error_requests = len(df[df['status'] >= 400])
        success_rate = ((total_requests - error_requests) / total_requests) * 100 if total_requests > 0 else 0
        
        with col1:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{total_requests}</div><div class="metric-label">Total Requests</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{unique_ips}</div><div class="metric-label">Unique IPs</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{error_requests}</div><div class="metric-label">Errors (4xx/5xx)</div></div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{success_rate:.1f}%</div><div class="metric-label">Success Rate</div></div>', unsafe_allow_html=True)
            
        st.write("---")
        
        # --- Geolocation & Map Section ---
        st.header("🌍 Geographical Traffic Map")
        with st.spinner("Geolocating IPs (this may take a moment for new IPs)..."):
            unique_ip_list = df['ip'].unique()
            locations = st.session_state.locator.batch_get_locations(unique_ip_list)
            
            # Map location data back to the dataframe
            df['country'] = df['ip'].map(lambda x: locations[x].get('country', 'Unknown'))
            df['city'] = df['ip'].map(lambda x: locations[x].get('city', 'Unknown'))
            df['lat'] = df['ip'].map(lambda x: locations[x].get('lat'))
            df['lon'] = df['ip'].map(lambda x: locations[x].get('lon'))
            
            # Filter out entries without valid lat/lon for the map
            map_data = df.dropna(subset=['lat', 'lon'])
            
            if not map_data.empty:
                st.map(map_data, zoom=1)
            else:
                st.info("No valid geographical coordinates found to display on the map.")

        st.write("---")
        
        # --- Charts Section ---
        st.header("📈 Traffic Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Top 10 Active IPs")
            top_ips = df['ip'].value_counts().head(10).reset_index()
            top_ips.columns = ['IP Address', 'Request Count']
            fig_ips = px.bar(top_ips, x='Request Count', y='IP Address', orientation='h', color='Request Count', color_continuous_scale='Blues')
            fig_ips.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_ips, use_container_width=True)
            
        with col2:
            st.subheader("Top 10 Requested Endpoints")
            top_endpoints = df['endpoint'].value_counts().head(10).reset_index()
            top_endpoints.columns = ['Endpoint', 'Request Count']
            fig_endpoints = px.bar(top_endpoints, x='Request Count', y='Endpoint', orientation='h', color='Request Count', color_continuous_scale='Teal')
            fig_endpoints.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_endpoints, use_container_width=True)
            
        col3, col4 = st.columns(2)
        
        with col3:
            st.subheader("HTTP Status Codes")
            status_counts = df['status'].value_counts().reset_index()
            status_counts.columns = ['Status Code', 'Count']
            # Convert status code to string for categorical coloring
            status_counts['Status Code'] = status_counts['Status Code'].astype(str)
            fig_status = px.pie(status_counts, values='Count', names='Status Code', hole=0.4)
            st.plotly_chart(fig_status, use_container_width=True)
            
        with col4:
            st.subheader("Traffic by Country")
            country_counts = df['country'].value_counts().head(10).reset_index()
            country_counts.columns = ['Country', 'Request Count']
            fig_countries = px.bar(country_counts, x='Country', y='Request Count', color='Request Count', color_continuous_scale='Purples')
            st.plotly_chart(fig_countries, use_container_width=True)

        st.write("---")
        
        # --- Data Table Section ---
        st.header("📋 Raw Log Data")
        
        # Optional filtering
        filter_status = st.multiselect("Filter by Status Code", options=df['status'].unique())
        display_df = df
        if filter_status:
            display_df = df[df['status'].isin(filter_status)]
            
        st.dataframe(display_df, use_container_width=True)
        
        # Download button for parsed data
        csv = display_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Data as CSV",
            data=csv,
            file_name='parsed_logs.csv',
            mime='text/csv',
        )
else:
    st.info("Please upload a log file to begin analysis. You can use the `sample_access.log` provided in the project folder.")
