# Streamlit Dashboard for Smart Home Energy Consumption Predictor
# Interactive dashboard for monitoring and predicting energy consumption

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import requests
import json
import time

# Page configuration
st.set_page_config(
    page_title="Smart Home Energy Dashboard",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(90deg, #4CAF50, #45a049);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .optimization-card {
        background: #f0f8ff;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4CAF50;
        margin: 0.5rem 0;
    }
    .prediction-card {
        background: #fff5ee;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ff6347;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'predictions_history' not in st.session_state:
    st.session_state.predictions_history = []

if 'api_url' not in st.session_state:
    st.session_state.api_url = 'http://localhost:5000'

def call_api(endpoint, method='GET', data=None):
    """Call the Flask API"""
    try:
        url = f"{st.session_state.api_url}{endpoint}"
        if method == 'GET':
            response = requests.get(url, timeout=10)
        else:
            response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except:
        return None

def generate_sample_data():
    """Generate sample data when API is not available"""
    current_time = datetime.now()
    
    # Generate 24-hour sample data
    hours = []
    consumption = []
    solar = []
    
    for i in range(24):
        time_point = current_time + timedelta(hours=i)
        hour = time_point.hour
        
        # Realistic daily pattern
        daily_pattern = 1.5 + 1.0 * np.sin((hour - 6) * np.pi / 12) + 0.5 * np.sin((hour - 18) * np.pi / 6)
        consumption_val = max(1.0, daily_pattern + np.random.normal(0, 0.2))
        
        # Solar generation (daylight hours only)
        if 6 <= hour <= 18:
            solar_val = max(0, 2.5 * np.sin((hour - 6) * np.pi / 12) + np.random.normal(0, 0.3))
        else:
            solar_val = 0
        
        hours.append(time_point)
        consumption.append(consumption_val)
        solar.append(solar_val)
    
    return pd.DataFrame({
        'timestamp': hours,
        'predicted_consumption': consumption,
        'solar_generation': solar,
        'net_consumption': [max(0, c - s) for c, s in zip(consumption, solar)]
    })

def create_consumption_chart(data):
    """Create consumption visualization"""
    fig = go.Figure()
    
    # Add consumption trace
    fig.add_trace(go.Scatter(
        x=data['timestamp'],
        y=data['predicted_consumption'],
        mode='lines+markers',
        name='Total Consumption',
        line=dict(color='#FF6B6B', width=3),
        fill='tonexty'
    ))
    
    # Add solar generation if available
    if 'solar_generation' in data.columns:
        fig.add_trace(go.Scatter(
            x=data['timestamp'],
            y=data['solar_generation'],
            mode='lines+markers',
            name='Solar Generation',
            line=dict(color='#4ECDC4', width=2),
            fill='tozeroy'
        ))
    
    # Add net consumption
    if 'net_consumption' in data.columns:
        fig.add_trace(go.Scatter(
            x=data['timestamp'],
            y=data['net_consumption'],
            mode='lines',
            name='Net Consumption',
            line=dict(color='#45B7D1', width=2, dash='dash')
        ))
    
    fig.update_layout(
        title='Energy Consumption Forecast (24 Hours)',
        xaxis_title='Time',
        yaxis_title='Energy (kWh)',
        hovermode='x unified',
        template='plotly_white',
        height=500
    )
    
    return fig

def create_appliance_breakdown_chart(appliances_data):
    """Create appliance breakdown pie chart"""
    if not appliances_data:
        return None
    
    labels = list(appliances_data.keys())
    values = list(appliances_data.values())
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    fig = go.Figure(data=[go.Pie(
        labels=[label.replace('_', ' ').title() for label in labels],
        values=values,
        marker=dict(colors=colors[:len(labels)]),
        textinfo='label+percent',
        textposition='outside'
    )])
    
    fig.update_layout(
        title='Appliance Energy Breakdown',
        height=400
    )
    
    return fig

# Main Dashboard
st.markdown('<h1 class="main-header">🏠 Smart Home Energy Dashboard</h1>', unsafe_allow_html=True)

# Sidebar for controls
st.sidebar.title("⚙️ Controls")
st.sidebar.markdown("---")

# API connection status
api_status = call_api('/health')
if api_status:
    st.sidebar.success("✅ API Connected")
else:
    st.sidebar.error("❌ API Offline - Using Sample Data")

# Input controls
st.sidebar.subheader("📊 Prediction Parameters")

temperature = st.sidebar.slider("Temperature (°C)", -10, 40, 22)
humidity = st.sidebar.slider("Humidity (%)", 0, 100, 50)
solar_enabled = st.sidebar.checkbox("Solar Panels", value=True)
weekend = st.sidebar.selectbox("Day Type", ["Weekday", "Weekend"])

# Real-time prediction
st.sidebar.markdown("---")
st.sidebar.subheader("⚡ Real-time Prediction")

if st.sidebar.button("🔮 Predict Now"):
    current_hour = datetime.now().hour
    prediction_data = {
        'temperature': temperature,
        'humidity': humidity,
        'hour': current_hour,
        'is_weekend': 1 if weekend == "Weekend" else 0,
        'solar_generation': 0.5 if solar_enabled else 0
    }
    
    # Try API call
    result = call_api('/predict', 'POST', prediction_data)
    
    if result:
        consumption = result['predicted_consumption']
        confidence = result['confidence']
        st.sidebar.success(f"⚡ **{consumption:.2f} kWh**")
        st.sidebar.info(f"Confidence: {confidence}")
    else:
        # Fallback calculation
        base_consumption = 2.0 + (abs(temperature - 22) * 0.1) + (humidity - 50) * 0.01
        st.sidebar.success(f"⚡ **{base_consumption:.2f} kWh** (Sample)")

# Main content area
col1, col2, col3, col4 = st.columns(4)

# Key metrics
with col1:
    st.markdown('<div class="metric-card"><h3>Current Consumption</h3><h2>2.45 kWh</h2></div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="metric-card"><h3>Daily Total</h3><h2>58.8 kWh</h2></div>', unsafe_allow_html=True)

with col3:
    st.markdown('<div class="metric-card"><h3>Solar Generated</h3><h2>12.3 kWh</h2></div>', unsafe_allow_html=True)

with col4:
    st.markdown('<div class="metric-card"><h3>Cost Today</h3><h2>$7.42</h2></div>', unsafe_allow_html=True)

# Tabs for different views
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Forecast", "🏠 Appliances", "💡 Optimization", "📊 Analytics", "⚙️ Settings"])

with tab1:
    st.subheader("24-Hour Energy Consumption Forecast")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Get forecast data
        forecast_result = call_api('/forecast', 'POST', {
            'temperature': temperature,
            'humidity': humidity
        })
        
        if forecast_result and 'forecast' in forecast_result:
            forecast_df = pd.DataFrame(forecast_result['forecast'])
            forecast_df['timestamp'] = pd.to_datetime(forecast_df['timestamp'])
            fig = create_consumption_chart(forecast_df)
            st.plotly_chart(fig, use_container_width=True)
        else:
            # Use sample data
            sample_df = generate_sample_data()
            fig = create_consumption_chart(sample_df)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📋 Forecast Summary")
        if forecast_result and 'summary' in forecast_result:
            summary = forecast_result['summary']
            st.metric("Total 24h", f"{summary['total_consumption_24h']:.1f} kWh")
            st.metric("Solar Generated", f"{summary['total_solar_generation_24h']:.1f} kWh")
            st.metric("Net Consumption", f"{summary['net_consumption_24h']:.1f} kWh")
            st.metric("Peak Hour", f"{summary['peak_consumption']['hour']}:00")
        else:
            st.metric("Total 24h", "45.2 kWh")
            st.metric("Solar Generated", "18.5 kWh")
            st.metric("Net Consumption", "26.7 kWh")
            st.metric("Peak Hour", "19:00")

with tab2:
    st.subheader("🏠 Appliance Energy Breakdown")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Get appliance data
        appliance_result = call_api('/appliances', 'POST', {
            'temperature': temperature,
            'humidity': humidity,
            'hour': datetime.now().hour
        })
        
        if appliance_result and 'appliance_breakdown' in appliance_result:
            appliance_data = appliance_result['appliance_breakdown']
            fig = create_appliance_breakdown_chart(appliance_data)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        else:
            # Sample appliance data
            sample_appliances = {
                'hvac': 1.2,
                'water_heater': 0.8,
                'lighting': 0.4,
                'kitchen': 0.3,
                'entertainment': 0.2,
                'others': 0.3
            }
            fig = create_appliance_breakdown_chart(sample_appliances)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📱 Smart Controls")
        
        # Appliance controls
        st.markdown("**HVAC System**")
        hvac_temp = st.slider("Target Temperature", 18, 26, 22)
        hvac_mode = st.selectbox("Mode", ["Auto", "Cool", "Heat", "Off"])
        
        st.markdown("**Water Heater**")
        water_temp = st.slider("Water Temperature", 40, 70, 55)
        water_schedule = st.checkbox("Smart Scheduling", value=True)
        
        st.markdown("**Lighting**")
        lighting_auto = st.checkbox("Auto Dimming", value=True)
        lighting_schedule = st.checkbox("Occupancy Control", value=True)
        
        if st.button("💾 Save Settings"):
            st.success("Settings saved successfully!")

with tab3:
    st.subheader("💡 Energy Optimization Recommendations")
    
    # Get optimization strategies
    optimization_result = call_api('/optimize')
    
    if optimization_result and 'strategies' in optimization_result:
        strategies = optimization_result['strategies']
    else:
        # Sample strategies
        strategies = [
            {
                "id": 1,
                "title": "Peak Load Shifting",
                "description": "Shift high-energy appliances to off-peak hours (10 PM - 6 AM)",
                "potential_savings": "15-25%",
                "priority": "High",
                "implementation": [
                    "Schedule dishwasher during off-peak hours",
                    "Use timer for water heater",
                    "Set HVAC to pre-cool/heat before peak hours"
                ]
            },
            {
                "id": 2,
                "title": "Solar Energy Optimization",
                "description": "Maximize usage of solar energy during generation hours",
                "potential_savings": "20-30%",
                "priority": "High",
                "implementation": [
                    "Run appliances during 10 AM - 4 PM",
                    "Install battery storage system",
                    "Use smart inverters"
                ]
            },
            {
                "id": 3,
                "title": "HVAC Efficiency",
                "description": "Optimize heating and cooling system performance",
                "potential_savings": "10-20%",
                "priority": "Medium",
                "implementation": [
                    "Install programmable thermostats",
                    "Improve home insulation",
                    "Regular HVAC maintenance"
                ]
            }
        ]
    
    for strategy in strategies:
        priority_color = "🔴" if strategy.get('priority') == 'High' else "🟡"
        
        st.markdown(f"""
        <div class="optimization-card">
        <h4>{priority_color} {strategy.get('title', 'Optimization Strategy')}</h4>
        <p>{strategy.get('description', 'No description available')}</p>
        <p><strong>Potential Savings:</strong> {strategy.get('potential_savings', 'N/A')}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if 'implementation' in strategy and strategy['implementation']:
            with st.expander("📋 Implementation Steps"):
                for step in strategy['implementation']:
                    st.write(f"• {step}")

with tab4:
    st.subheader("📊 Energy Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Historical consumption trend
        dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
        consumption_trend = [2.0 + 0.5 * np.sin(i * 0.2) + np.random.normal(0, 0.3) for i in range(len(dates))]
        
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=dates,
            y=consumption_trend,
            mode='lines+markers',
            name='Daily Average Consumption',
            line=dict(color='#4ECDC4', width=2)
        ))
        
        fig_trend.update_layout(
            title='30-Day Consumption Trend',
            xaxis_title='Date',
            yaxis_title='Average kWh',
            template='plotly_white'
        )
        
        st.plotly_chart(fig_trend, use_container_width=True)
    
    with col2:
        # Cost analysis
        cost_per_kwh = st.number_input("Cost per kWh ($)", min_value=0.05, max_value=0.50, value=0.12, step=0.01)
        
        monthly_consumption = sum(consumption_trend)
        monthly_cost = monthly_consumption * cost_per_kwh * 30
        
        st.metric("Monthly Consumption", f"{monthly_consumption:.1f} kWh")
        st.metric("Monthly Cost", f"${monthly_cost:.2f}")
        st.metric("Cost per Day", f"${monthly_cost/30:.2f}")
        
        # Efficiency score
        efficiency_score = max(0, 100 - (monthly_consumption - 60) * 2)
        st.metric("Efficiency Score", f"{efficiency_score:.0f}/100")
        
        if efficiency_score >= 80:
            st.success("🟢 Excellent efficiency!")
        elif efficiency_score >= 60:
            st.warning("🟡 Good efficiency")
        else:
            st.error("🔴 Room for improvement")

with tab5:
    st.subheader("⚙️ Dashboard Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**API Configuration**")
        api_url = st.text_input("API URL", value=st.session_state.api_url)
        if st.button("Test Connection"):
            test_result = call_api('/health')
            if test_result:
                st.success("✅ Connection successful!")
            else:
                st.error("❌ Connection failed")
        
        st.markdown("**Data Refresh**")
        auto_refresh = st.checkbox("Auto Refresh", value=False)
        refresh_interval = st.slider("Refresh Interval (seconds)", 5, 300, 30)
        
        if auto_refresh:
            time.sleep(refresh_interval)
            st.rerun()
    
    with col2:
        st.markdown("**Notifications**")
        notify_high_usage = st.checkbox("High Usage Alerts", value=True)
        notify_optimization = st.checkbox("Optimization Tips", value=True)
        notify_cost = st.checkbox("Cost Alerts", value=False)
        
        st.markdown("**Display Options**")
        theme = st.selectbox("Theme", ["Light", "Dark"])
        show_predictions = st.checkbox("Show Predictions", value=True)
        show_solar = st.checkbox("Show Solar Data", value=True)
        
        if st.button("💾 Save Preferences"):
            st.success("Preferences saved!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
🏠 Smart Home Energy Consumption Predictor | 
Built with Streamlit & Machine Learning | 
Last updated: {}
</div>
""".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)