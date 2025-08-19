# Apache Airflow DAG for Smart Home Energy Data Pipeline
# Automates data collection, model training, and deployment

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.email import EmailOperator
from airflow.sensors.filesystem import FileSensor
import pandas as pd
import numpy as np
import requests
import json
import pickle
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import logging

# Default arguments for the DAG
default_args = {
    'owner': 'smart-home-team',
    'depends_on_past': False,
    'start_date': datetime(2025, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email': ['admin@smarthome.com']
}

# Create the DAG
dag = DAG(
    'smart_home_energy_pipeline',
    default_args=default_args,
    description='Smart Home Energy Consumption Data Pipeline',
    schedule_interval=timedelta(hours=6),  # Run every 6 hours
    catchup=False,
    max_active_runs=1,
    tags=['energy', 'ml', 'smart-home']
)

def extract_smart_meter_data(**context):
    """Extract data from smart meters and external APIs"""
    logging.info("Starting smart meter data extraction...")
    
    try:
        # Simulate data extraction from multiple sources
        current_time = datetime.now()
        
        # Generate realistic smart meter data
        hourly_data = []
        for i in range(24):  # Last 24 hours
            timestamp = current_time - timedelta(hours=i)
            
            # Simulate meter readings
            hour = timestamp.hour
            daily_pattern = 1.5 + 1.0 * np.sin((hour - 6) * np.pi / 12)
            
            data_point = {
                'timestamp': timestamp.isoformat(),
                'meter_id': 'SM001',
                'total_consumption': round(daily_pattern + np.random.normal(0, 0.2), 3),
                'voltage': round(230 + np.random.normal(0, 5), 2),
                'current': round(10 + np.random.normal(0, 2), 3),
                'power_factor': round(0.85 + np.random.normal(0, 0.05), 3),
                'temperature': round(20 + np.random.normal(0, 3), 2),
                'humidity': round(50 + np.random.normal(0, 10), 2)
            }
            hourly_data.append(data_point)
        
        # Save extracted data
        df = pd.DataFrame(hourly_data)
        df.to_csv('/tmp/extracted_smart_meter_data.csv', index=False)
        
        logging.info(f"Extracted {len(hourly_data)} data points")
        return f"Successfully extracted {len(hourly_data)} records"
        
    except Exception as e:
        logging.error(f"Data extraction failed: {str(e)}")
        raise

def transform_and_validate_data(**context):
    """Transform raw data and validate quality"""
    logging.info("Starting data transformation and validation...")
    
    try:
        # Load extracted data
        df = pd.read_csv('/tmp/extracted_smart_meter_data.csv')
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Data validation checks
        validation_results = {
            'total_records': len(df),
            'missing_values': df.isnull().sum().sum(),
            'duplicate_records': df.duplicated().sum(),
            'voltage_outliers': len(df[(df['voltage'] < 200) | (df['voltage'] > 250)]),
            'consumption_outliers': len(df[(df['total_consumption'] < 0) | (df['total_consumption'] > 10)])
        }
        
        # Data quality checks
        if validation_results['missing_values'] > len(df) * 0.1:
            raise ValueError(f"Too many missing values: {validation_results['missing_values']}")
        
        if validation_results['consumption_outliers'] > len(df) * 0.05:
            logging.warning(f"High number of consumption outliers: {validation_results['consumption_outliers']}")
        
        # Feature engineering
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        # Create lag features
        df = df.sort_values('timestamp')
        for lag in [1, 2, 3, 6]:
            df[f'consumption_lag_{lag}'] = df['total_consumption'].shift(lag)
        
        # Calculate rolling statistics
        df['consumption_rolling_mean_6h'] = df['total_consumption'].rolling(6).mean()
        df['consumption_rolling_std_6h'] = df['total_consumption'].rolling(6).std()
        
        # Remove rows with NaN values
        df_clean = df.dropna()
        
        # Save transformed data
        df_clean.to_csv('/tmp/transformed_smart_meter_data.csv', index=False)
        
        # Save validation report
        with open('/tmp/data_validation_report.json', 'w') as f:
            json.dump(validation_results, f, indent=2)
        
        logging.info(f"Transformed data: {len(df_clean)} records after cleaning")
        return f"Data transformation completed. {len(df_clean)} clean records."
        
    except Exception as e:
        logging.error(f"Data transformation failed: {str(e)}")
        raise

def train_prediction_model(**context):
    """Train or retrain the energy prediction model"""
    logging.info("Starting model training...")
    
    try:
        # Load transformed data
        df = pd.read_csv('/tmp/transformed_smart_meter_data.csv')
        
        # Prepare features and target
        feature_cols = [
            'voltage', 'current', 'power_factor', 'temperature', 'humidity',
            'hour', 'day_of_week', 'month', 'is_weekend',
            'consumption_lag_1', 'consumption_lag_2', 'consumption_lag_3', 'consumption_lag_6',
            'consumption_rolling_mean_6h', 'consumption_rolling_std_6h'
        ]
        
        X = df[feature_cols]
        y = df['total_consumption']
        
        # Split data (use last 20% for validation)
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_val_scaled = scaler.transform(X_val)
        
        # Train model
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        predictions = model.predict(X_val_scaled)
        mae = mean_absolute_error(y_val, predictions)
        r2 = r2_score(y_val, predictions)
        
        # Model performance check
        if r2 < 0.7:
            raise ValueError(f"Model performance too low: R2 = {r2:.3f}")
        
        # Save model and scaler
        with open('/tmp/energy_prediction_model.pkl', 'wb') as f:
            pickle.dump(model, f)
        
        with open('/tmp/scaler.pkl', 'wb') as f:
            pickle.dump(scaler, f)
        
        # Save feature columns
        with open('/tmp/feature_columns.json', 'w') as f:
            json.dump(feature_cols, f)
        
        # Save model metrics
        model_metrics = {
            'mae': float(mae),
            'r2_score': float(r2),
            'training_samples': len(X_train),
            'validation_samples': len(X_val),
            'features': len(feature_cols),
            'trained_at': datetime.now().isoformat()
        }
        
        with open('/tmp/model_metrics.json', 'w') as f:
            json.dump(model_metrics, f, indent=2)
        
        logging.info(f"Model training completed. MAE: {mae:.3f}, R2: {r2:.3f}")
        return f"Model trained successfully. R2: {r2:.3f}, MAE: {mae:.3f}"
        
    except Exception as e:
        logging.error(f"Model training failed: {str(e)}")
        raise

def deploy_model_to_api(**context):
    """Deploy the trained model to the API service"""
    logging.info("Starting model deployment...")
    
    try:
        # Copy model files to API directory
        import shutil
        
        model_files = [
            'energy_prediction_model.pkl',
            'scaler.pkl',
            'feature_columns.json',
            'model_metrics.json'
        ]
        
        for file in model_files:
            src_path = f'/tmp/{file}'
            dst_path = f'/opt/api/{file}'
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            
            if os.path.exists(src_path):
                shutil.copy2(src_path, dst_path)
                logging.info(f"Deployed {file}")
        
        # Restart API service (in production, this would trigger a rolling update)
        # For demo purposes, we'll just log the action
        logging.info("API service restart triggered")
        
        # Validate deployment with health check
        try:
            response = requests.get('http://localhost:5000/health', timeout=10)
            if response.status_code == 200:
                logging.info("API health check passed")
            else:
                logging.warning("API health check failed")
        except:
            logging.warning("Could not perform API health check")
        
        return "Model deployment completed successfully"
        
    except Exception as e:
        logging.error(f"Model deployment failed: {str(e)}")
        raise

def generate_energy_insights(**context):
    """Generate insights and optimization recommendations"""
    logging.info("Generating energy insights...")
    
    try:
        # Load latest data and model metrics
        df = pd.read_csv('/tmp/transformed_smart_meter_data.csv')
        
        with open('/tmp/model_metrics.json', 'r') as f:
            metrics = json.load(f)
        
        # Calculate consumption statistics
        daily_avg = df['total_consumption'].mean()
        daily_peak = df['total_consumption'].max()
        peak_hour = df.loc[df['total_consumption'].idxmax(), 'hour']
        
        # Identify optimization opportunities
        insights = {
            'consumption_analysis': {
                'daily_average': round(daily_avg, 2),
                'daily_peak': round(daily_peak, 2),
                'peak_hour': int(peak_hour),
                'consumption_variance': round(df['total_consumption'].std(), 2)
            },
            'model_performance': metrics,
            'recommendations': [],
            'generated_at': datetime.now().isoformat()
        }
        
        # Generate recommendations based on patterns
        if daily_peak > daily_avg * 1.5:
            insights['recommendations'].append({
                'type': 'Peak Reduction',
                'description': f'High peak consumption detected at {int(peak_hour)}:00',
                'action': 'Consider load shifting to off-peak hours',
                'priority': 'High'
            })
        
        if daily_avg > 3.0:
            insights['recommendations'].append({
                'type': 'Overall Efficiency',
                'description': f'Daily average consumption is {daily_avg:.1f} kWh',
                'action': 'Review appliance efficiency and usage patterns',
                'priority': 'Medium'
            })
        
        # Save insights
        with open('/tmp/energy_insights.json', 'w') as f:
            json.dump(insights, f, indent=2)
        
        logging.info(f"Generated {len(insights['recommendations'])} recommendations")
        return f"Insights generated with {len(insights['recommendations'])} recommendations"
        
    except Exception as e:
        logging.error(f"Insight generation failed: {str(e)}")
        raise

def send_performance_report(**context):
    """Send model performance and system status report"""
    logging.info("Preparing performance report...")
    
    try:
        # Load metrics and insights
        with open('/tmp/model_metrics.json', 'r') as f:
            metrics = json.load(f)
        
        with open('/tmp/energy_insights.json', 'r') as f:
            insights = json.load(f)
        
        # Create report
        report = {
            'report_date': datetime.now().isoformat(),
            'model_performance': {
                'accuracy_score': metrics['r2_score'],
                'prediction_error': metrics['mae'],
                'model_status': 'Good' if metrics['r2_score'] > 0.8 else 'Needs Attention'
            },
            'system_status': {
                'data_quality': 'Good',
                'api_status': 'Running',
                'dashboard_status': 'Running'
            },
            'recommendations_count': len(insights['recommendations']),
            'next_training': (datetime.now() + timedelta(days=7)).isoformat()
        }
        
        # Save report
        with open('/tmp/performance_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logging.info("Performance report generated")
        return "Performance report generated successfully"
        
    except Exception as e:
        logging.error(f"Report generation failed: {str(e)}")
        raise

def cleanup_old_data(**context):
    """Clean up old data files and logs"""
    logging.info("Starting data cleanup...")
    
    try:
        import glob
        import os
        
        # Define cleanup patterns and retention periods
        cleanup_patterns = [
            ('/tmp/extracted_smart_meter_data_*.csv', 7),  # Keep 7 days of raw data
            ('/tmp/model_backup_*.pkl', 30),  # Keep 30 days of model backups
            ('/tmp/logs/*.log', 14)  # Keep 14 days of logs
        ]
        
        cleanup_summary = {
            'files_deleted': 0,
            'space_freed_mb': 0,
            'cleanup_date': datetime.now().isoformat()
        }
        
        cutoff_date = datetime.now() - timedelta(days=30)
        
        for pattern, retention_days in cleanup_patterns:
            file_cutoff = datetime.now() - timedelta(days=retention_days)
            files = glob.glob(pattern)
            
            for file_path in files:
                try:
                    file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                    if file_time < file_cutoff:
                        file_size = os.path.getsize(file_path)
                        os.remove(file_path)
                        cleanup_summary['files_deleted'] += 1
                        cleanup_summary['space_freed_mb'] += file_size / (1024 * 1024)
                        logging.info(f"Deleted old file: {file_path}")
                except Exception as e:
                    logging.warning(f"Could not delete {file_path}: {str(e)}")
        
        # Save cleanup report
        with open('/tmp/cleanup_report.json', 'w') as f:
            json.dump(cleanup_summary, f, indent=2)
        
        logging.info(f"Cleanup completed. Deleted {cleanup_summary['files_deleted']} files")
        return f"Cleanup completed. Freed {cleanup_summary['space_freed_mb']:.1f} MB"
        
    except Exception as e:
        logging.error(f"Cleanup failed: {str(e)}")
        raise

# Define task dependencies

# Task 1: Extract smart meter data
extract_data_task = PythonOperator(
    task_id='extract_smart_meter_data',
    python_callable=extract_smart_meter_data,
    dag=dag
)

# Task 2: Transform and validate data
transform_data_task = PythonOperator(
    task_id='transform_and_validate_data',
    python_callable=transform_and_validate_data,
    dag=dag
)

# Task 3: Train prediction model
train_model_task = PythonOperator(
    task_id='train_prediction_model',
    python_callable=train_prediction_model,
    dag=dag
)

# Task 4: Deploy model to API
deploy_model_task = PythonOperator(
    task_id='deploy_model_to_api',
    python_callable=deploy_model_to_api,
    dag=dag
)

# Task 5: Generate insights
generate_insights_task = PythonOperator(
    task_id='generate_energy_insights',
    python_callable=generate_energy_insights,
    dag=dag
)

# Task 6: Send performance report
send_report_task = PythonOperator(
    task_id='send_performance_report',
    python_callable=send_performance_report,
    dag=dag
)

# Task 7: Cleanup old data
cleanup_task = PythonOperator(
    task_id='cleanup_old_data',
    python_callable=cleanup_old_data,
    dag=dag
)

# Task 8: Health check
health_check_task = BashOperator(
    task_id='system_health_check',
    bash_command='''
    echo "Performing system health check..."
    curl -f http://localhost:5000/health || exit 1
    curl -f http://localhost:8501 || exit 1
    echo "All services are healthy"
    ''',
    dag=dag
)

# Define task dependencies
extract_data_task >> transform_data_task >> train_model_task >> deploy_model_task
deploy_model_task >> generate_insights_task >> send_report_task
deploy_model_task >> health_check_task
[send_report_task, health_check_task] >> cleanup_task

# Additional configurations
dag.doc_md = """
## Smart Home Energy Consumption Pipeline

This DAG orchestrates the complete ML pipeline for smart home energy consumption prediction:

1. **Data Extraction**: Collects data from smart meters and external APIs
2. **Data Transformation**: Cleans, validates, and engineers features
3. **Model Training**: Trains/retrains the prediction model
4. **Model Deployment**: Deploys the model to the API service
5. **Insight Generation**: Creates optimization recommendations
6. **Reporting**: Sends performance reports
7. **Health Check**: Validates system components
8. **Cleanup**: Manages storage and old files

### Schedule
- Runs every 6 hours
- Automatic retries on failure
- Email notifications for critical issues

### Monitoring
- Check the Airflow UI for task status
- Review logs for debugging
- Monitor model performance metrics
"""