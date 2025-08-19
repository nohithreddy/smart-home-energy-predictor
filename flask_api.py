# Flask API for Smart Home Energy Consumption Predictor
# This file provides REST API endpoints for energy prediction and optimization

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
import numpy as np
import pickle
import json
from datetime import datetime, timedelta
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Global variables for model and data
model = None
scaler = None
feature_columns = []
optimization_strategies = []

def load_models():
    """Load the trained model and preprocessing objects"""
    global model, scaler, feature_columns, optimization_strategies
    
    try:
        # Load model
        with open('energy_prediction_model.pkl', 'rb') as f:
            model = pickle.load(f)
        
        # Load scaler
        with open('scaler.pkl', 'rb') as f:
            scaler = pickle.load(f)
        
        # Load feature columns
        with open('feature_columns.json', 'r') as f:
            feature_columns = json.load(f)
        
        # Load optimization strategies
        with open('optimization_strategies.json', 'r') as f:
            optimization_strategies = json.load(f)
            
        logger.info("Models and data loaded successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error loading models: {str(e)}")
        return False

def create_features(data):
    """Create time-based features from input data"""
    
    # Parse timestamp if provided
    if 'timestamp' in data:
        ts = pd.to_datetime(data['timestamp'])
        hour = ts.hour
        day_of_week = ts.weekday()
        month = ts.month
        is_weekend = 1 if day_of_week >= 5 else 0
    else:
        hour = data.get('hour', datetime.now().hour)
        day_of_week = data.get('day_of_week', datetime.now().weekday())
        month = data.get('month', datetime.now().month)
        is_weekend = data.get('is_weekend', 0)
    
    # Create time-based features
    features = {
        'solar_generation': data.get('solar_generation', 0.5),
        'voltage': data.get('voltage', 230.0),
        'current': data.get('current', 10.0),
        'power_factor': data.get('power_factor', 0.85),
        'temperature': data.get('temperature', 20.0),
        'humidity': data.get('humidity', 50.0),
        'hour_sin': np.sin(2 * np.pi * hour / 24),
        'hour_cos': np.cos(2 * np.pi * hour / 24),
        'day_sin': np.sin(2 * np.pi * day_of_week / 7),
        'day_cos': np.cos(2 * np.pi * day_of_week / 7),
        'month_sin': np.sin(2 * np.pi * month / 12),
        'month_cos': np.cos(2 * np.pi * month / 12),
        'is_weekend': is_weekend,
        # Default lag features (would need historical data in production)
        'total_consumption_lag_1': data.get('recent_consumption', 2.5),
        'total_consumption_lag_2': data.get('recent_consumption', 2.4),
        'total_consumption_lag_3': data.get('recent_consumption', 2.3),
        'total_consumption_lag_6': data.get('recent_consumption', 2.2),
        'total_consumption_lag_12': data.get('recent_consumption', 2.1),
        'total_consumption_lag_24': data.get('recent_consumption', 2.0),
        'total_consumption_rolling_mean_24': data.get('recent_consumption', 2.3),
        'total_consumption_rolling_std_24': data.get('consumption_std', 0.3),
        'total_consumption_rolling_mean_168': data.get('weekly_avg', 2.5)
    }
    
    return features

@app.route('/')
def home():
    """Home page with API documentation"""
    api_docs = {
        "title": "Smart Home Energy Prediction API",
        "version": "1.0.0",
        "description": "REST API for predicting household energy consumption and providing optimization recommendations",
        "endpoints": {
            "/predict": "POST - Predict energy consumption",
            "/optimize": "GET - Get optimization strategies", 
            "/health": "GET - Health check",
            "/forecast": "POST - Get 24-hour forecast",
            "/appliances": "POST - Predict appliance-specific consumption"
        },
        "example_request": {
            "temperature": 25.0,
            "humidity": 60.0,
            "hour": 18,
            "is_weekend": 0,
            "solar_generation": 0.5
        }
    }
    
    return jsonify(api_docs)

@app.route('/health', methods=['GET'])
def health_check():
    """API health check endpoint"""
    status = {
        "status": "healthy" if model is not None else "unhealthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": model is not None,
        "version": "1.0.0"
    }
    return jsonify(status)

@app.route('/predict', methods=['POST'])
def predict_consumption():
    """Predict energy consumption for given conditions"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "No input data provided"}), 400
        
        # Create features
        features = create_features(data)
        
        # Prepare feature vector
        feature_vector = [features.get(col, 0) for col in feature_columns]
        feature_array = np.array(feature_vector).reshape(1, -1)
        
        # Make prediction
        prediction = model.predict(feature_array)[0]
        
        # Calculate confidence based on feature values
        confidence = "High" if 2.0 <= prediction <= 4.0 else "Medium"
        
        response = {
            "predicted_consumption": round(float(prediction), 3),
            "unit": "kWh",
            "confidence": confidence,
            "timestamp": datetime.now().isoformat(),
            "input_features": {k: round(v, 3) if isinstance(v, float) else v 
                             for k, v in features.items()}
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

@app.route('/forecast', methods=['POST'])
def forecast_24h():
    """Generate 24-hour energy consumption forecast"""
    try:
        data = request.json or {}
        base_time = datetime.now()
        
        forecast = []
        
        for hour_offset in range(24):
            future_time = base_time + timedelta(hours=hour_offset)
            
            # Create prediction data for this hour
            hour_data = {
                'timestamp': future_time.isoformat(),
                'hour': future_time.hour,
                'day_of_week': future_time.weekday(),
                'month': future_time.month,
                'temperature': data.get('temperature', 20.0) + np.random.normal(0, 2),
                'humidity': data.get('humidity', 50.0) + np.random.normal(0, 5),
                'solar_generation': max(0, 3 * np.sin(max(0, (future_time.hour - 6) * np.pi / 12))) if 6 <= future_time.hour <= 18 else 0
            }
            
            features = create_features(hour_data)
            feature_vector = [features.get(col, 0) for col in feature_columns]
            feature_array = np.array(feature_vector).reshape(1, -1)
            
            prediction = model.predict(feature_array)[0]
            
            forecast.append({
                "timestamp": future_time.isoformat(),
                "hour": future_time.hour,
                "predicted_consumption": round(float(prediction), 3),
                "solar_generation": round(hour_data['solar_generation'], 3),
                "net_consumption": round(max(0, prediction - hour_data['solar_generation']), 3)
            })
        
        # Calculate summary statistics
        total_consumption = sum(f['predicted_consumption'] for f in forecast)
        total_solar = sum(f['solar_generation'] for f in forecast)
        peak_hour = max(forecast, key=lambda x: x['predicted_consumption'])
        
        response = {
            "forecast": forecast,
            "summary": {
                "total_consumption_24h": round(total_consumption, 2),
                "total_solar_generation_24h": round(total_solar, 2),
                "net_consumption_24h": round(total_consumption - total_solar, 2),
                "peak_consumption": {
                    "hour": peak_hour['hour'],
                    "value": peak_hour['predicted_consumption']
                },
                "avg_hourly_consumption": round(total_consumption / 24, 3)
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Forecast error: {str(e)}")
        return jsonify({"error": f"Forecast failed: {str(e)}"}), 500

@app.route('/optimize', methods=['GET'])
def get_optimization_strategies():
    """Get energy optimization recommendations"""
    try:
        # You can add logic here to personalize recommendations based on usage patterns
        response = {
            "strategies": optimization_strategies,
            "total_strategies": len(optimization_strategies),
            "estimated_total_savings": "20-40%",
            "generated_at": datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Optimization error: {str(e)}")
        return jsonify({"error": f"Optimization failed: {str(e)}"}), 500

@app.route('/appliances', methods=['POST'])
def predict_appliance_consumption():
    """Predict individual appliance consumption"""
    try:
        data = request.json or {}
        
        # Simulate appliance breakdown based on total consumption
        total_prediction_data = {
            'temperature': data.get('temperature', 20.0),
            'humidity': data.get('humidity', 50.0),
            'hour': data.get('hour', datetime.now().hour)
        }
        
        features = create_features(total_prediction_data)
        feature_vector = [features.get(col, 0) for col in feature_columns]
        feature_array = np.array(feature_vector).reshape(1, -1)
        total_consumption = model.predict(feature_array)[0]
        
        # Typical appliance breakdown percentages
        appliance_breakdown = {
            'hvac': 0.35,
            'water_heater': 0.25,
            'lighting': 0.15,
            'kitchen': 0.10,
            'entertainment': 0.08,
            'others': 0.07
        }
        
        appliances = {}
        for appliance, percentage in appliance_breakdown.items():
            base_consumption = total_consumption * percentage
            # Add some variation based on time and conditions
            if appliance == 'hvac':
                # HVAC varies with temperature
                temp_factor = 1.0 + abs(data.get('temperature', 20.0) - 22) * 0.05
                base_consumption *= temp_factor
            elif appliance == 'lighting':
                # Lighting varies with time of day
                hour = data.get('hour', datetime.now().hour)
                light_factor = 1.5 if (hour < 7 or hour > 18) else 0.3
                base_consumption *= light_factor
            
            appliances[appliance] = round(max(0.1, base_consumption), 3)
        
        response = {
            "total_predicted_consumption": round(float(total_consumption), 3),
            "appliance_breakdown": appliances,
            "unit": "kWh",
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Appliance prediction error: {str(e)}")
        return jsonify({"error": f"Appliance prediction failed: {str(e)}"}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Load models on startup
    if not load_models():
        # Create dummy data for demo if models don't exist
        logger.warning("Models not found, running in demo mode")
        
        # Create dummy model
        from sklearn.ensemble import RandomForestRegressor
        model = RandomForestRegressor(n_estimators=10, random_state=42)
        
        # Create dummy data
        X_dummy = np.random.rand(100, 23)  # 23 features
        y_dummy = np.random.rand(100) * 3 + 1  # Energy consumption between 1-4 kWh
        model.fit(X_dummy, y_dummy)
        
        # Create dummy feature columns
        feature_columns = [
            'solar_generation', 'voltage', 'current', 'power_factor',
            'temperature', 'humidity', 'hour_sin', 'hour_cos', 'day_sin',
            'day_cos', 'month_sin', 'month_cos', 'is_weekend',
            'total_consumption_lag_1', 'total_consumption_lag_2', 'total_consumption_lag_3',
            'total_consumption_lag_6', 'total_consumption_lag_12', 'total_consumption_lag_24',
            'total_consumption_rolling_mean_24', 'total_consumption_rolling_std_24',
            'total_consumption_rolling_mean_168'
        ]
        
        # Default optimization strategies
        optimization_strategies = [
            {
                "id": 1,
                "category": "Peak Load Management",
                "title": "Time-of-Use Optimization",
                "description": "Shift high-energy appliances to off-peak hours",
                "potential_savings": "15-25%",
                "implementation": [
                    "Schedule dishwasher and washing machine during 10 PM - 6 AM",
                    "Use timer-controlled water heater",
                    "Implement smart thermostat scheduling"
                ],
                "priority": "High"
            }
        ]
    
    print("🚀 Starting Flask API server...")
    print("📡 API Endpoints:")
    print("  - GET  /         : API documentation")
    print("  - GET  /health   : Health check")
    print("  - POST /predict  : Energy prediction")
    print("  - POST /forecast : 24-hour forecast")
    print("  - GET  /optimize : Optimization strategies")
    print("  - POST /appliances : Appliance breakdown")
    
    app.run(host='0.0.0.0', port=5000, debug=True)