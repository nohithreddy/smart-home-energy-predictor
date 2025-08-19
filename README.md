# 🏠 Smart Home Energy Consumption Predictor

A comprehensive machine learning application for predicting household electricity usage and providing optimization strategies. This project implements a complete MLOps pipeline with real-time predictions, interactive dashboards, and automated data processing.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=Streamlit&logoColor=white)](https://streamlit.io/)

## 🚀 Features

### 🤖 Machine Learning Models
- **LSTM Networks** for time series forecasting
- **Transformer Models** for long-range dependency capture
- **Random Forest** for robust predictions
- **Hybrid Models** combining multiple approaches

### 📊 Interactive Dashboard
- Real-time energy consumption monitoring
- 24-hour consumption forecasting
- Appliance-level energy breakdown
- Cost analysis and projections
- Optimization recommendations

### 🔧 REST API
- Energy consumption prediction endpoints
- Appliance-specific consumption analysis
- Optimization strategy recommendations
- Health monitoring and metrics

### ⚙️ Automated Pipeline
- Apache Airflow for workflow orchestration
- Automated model training and deployment
- Data quality validation
- Performance monitoring and alerting

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Smart Meters  │───▶│  Data Pipeline  │───▶│  ML Models      │
│   IoT Sensors   │    │  (Airflow)      │    │  (LSTM/RF/etc)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │                        │
                              ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Dashboard │◀───│    Flask API    │◀───│  Model Storage  │
│   (Streamlit)   │    │   (REST API)    │    │   (Pickled)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.9+
- Git

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/smart-home-energy-predictor.git
cd smart-home-energy-predictor
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit configuration (optional)
nano .env
```

### 3. Deploy with Docker Compose
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

### 4. Access Applications
- **Dashboard**: http://localhost:8501 (Streamlit)
- **API**: http://localhost:5000 (Flask)
- **Airflow**: http://localhost:8080 (admin/admin)
- **Monitoring**: http://localhost:3000 (Grafana, optional)

## 📦 Manual Installation

### Local Development Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up data directory
mkdir -p data/{raw,processed,models}

# Start Flask API
python flask_api.py

# Start Streamlit dashboard (new terminal)
streamlit run streamlit_app.py

# Start Airflow (new terminal)
airflow webserver --port 8080
```

## 🔧 Configuration

### Environment Variables
```bash
# API Configuration
FLASK_ENV=production
API_HOST=0.0.0.0
API_PORT=5000

# Database
POSTGRES_USER=airflow
POSTGRES_PASSWORD=airflow
POSTGRES_DB=airflow

# Redis
REDIS_URL=redis://redis:6379/0

# ML Model Settings
MODEL_RETRAIN_INTERVAL=24h
PREDICTION_HORIZON=24h
```

### Model Configuration
```python
# config/model_config.py
MODEL_CONFIGS = {
    'random_forest': {
        'n_estimators': 100,
        'max_depth': 10,
        'random_state': 42
    },
    'lstm': {
        'sequence_length': 24,
        'hidden_units': 128,
        'dropout_rate': 0.2
    }
}
```

## 📡 API Endpoints

### Prediction Endpoints
```bash
# Predict current consumption
POST /predict
{
    "temperature": 25.0,
    "humidity": 60.0,
    "hour": 18,
    "is_weekend": 0
}

# Get 24-hour forecast
POST /forecast
{
    "temperature": 22.0,
    "humidity": 55.0
}

# Appliance breakdown
POST /appliances
{
    "temperature": 23.0,
    "hour": 20
}

# Optimization strategies
GET /optimize

# Health check
GET /health
```

### Response Format
```json
{
    "predicted_consumption": 2.45,
    "unit": "kWh",
    "confidence": "High",
    "timestamp": "2025-01-19T12:00:00Z"
}
```

## 🤖 Machine Learning Pipeline

### Data Sources
- Smart meter readings (consumption, voltage, current)
- Weather data (temperature, humidity)
- Time-based features (hour, day, season)
- Appliance usage patterns

### Feature Engineering
- Lag features (1h, 2h, 3h, 6h, 12h, 24h)
- Rolling statistics (mean, std, min, max)
- Cyclical encoding (hour, day, month)
- Weather impact variables

### Model Types
1. **Random Forest** - Baseline model, good interpretability
2. **LSTM** - Time series patterns, sequential dependencies
3. **Transformer** - Long-range dependencies, attention mechanism
4. **Ensemble** - Combination of multiple models

### Performance Metrics
- Mean Absolute Error (MAE)
- Root Mean Square Error (RMSE)
- Mean Absolute Percentage Error (MAPE)
- R² Score

## 📊 Dashboard Features

### Real-time Monitoring
- Current energy consumption
- Live appliance status
- Cost tracking
- Solar generation (if available)

### Forecasting
- 24-hour consumption forecast
- Peak demand predictions
- Cost projections
- Confidence intervals

### Optimization
- Peak load shifting recommendations
- Appliance scheduling suggestions
- Energy efficiency tips
- Cost saving strategies

### Analytics
- Historical consumption trends
- Usage pattern analysis
- Efficiency scoring
- Comparative benchmarking

## ⚙️ Airflow Pipeline

### DAG Overview
1. **Data Extraction** - Collect from smart meters
2. **Data Validation** - Quality checks and cleaning
3. **Feature Engineering** - Create ML features
4. **Model Training** - Train/retrain models
5. **Model Validation** - Performance testing
6. **Deployment** - Update production models
7. **Monitoring** - Track performance metrics

### Schedule
- Data extraction: Every hour
- Model training: Daily at 2 AM
- Full pipeline: Weekly on Sunday

## 🔧 Development

### Project Structure
```
smart-home-energy-predictor/
├── src/
│   ├── models/           # ML model definitions
│   ├── api/              # Flask API routes
│   ├── dashboard/        # Streamlit components
│   └── utils/            # Utility functions
├── airflow/
│   ├── dags/             # Airflow DAGs
│   └── plugins/          # Custom operators
├── data/
│   ├── raw/              # Raw data files
│   ├── processed/        # Cleaned data
│   └── models/           # Trained models
├── docker/               # Docker configurations
├── tests/                # Unit and integration tests
├── notebooks/            # Jupyter notebooks
└── config/               # Configuration files
```

### Testing
```bash
# Run unit tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src

# Run API tests
pytest tests/test_api.py -v

# Run integration tests
pytest tests/test_integration.py -v
```

### Code Quality
```bash
# Format code
black src/ tests/

# Check linting
flake8 src/ tests/

# Type checking
mypy src/
```

## 🚢 Deployment

### Docker Deployment
```bash
# Build and deploy
docker-compose up --build -d

# Scale services
docker-compose up --scale api=3 --scale dashboard=2
```

### Cloud Deployment

#### AWS ECS
```bash
# Build and push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker build -t smart-home-energy .
docker tag smart-home-energy:latest <account>.dkr.ecr.us-east-1.amazonaws.com/smart-home-energy:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/smart-home-energy:latest
```

#### Kubernetes
```bash
# Deploy to Kubernetes
kubectl apply -f k8s/
kubectl get pods
kubectl get services
```

### Monitoring and Logging
- Prometheus metrics collection
- Grafana dashboards
- ELK stack for log aggregation
- Health checks and alerts

## 📈 Performance Optimization

### Model Performance
- Feature selection optimization
- Hyperparameter tuning
- Cross-validation strategies
- Ensemble methods

### System Performance
- Redis caching for frequent predictions
- Database query optimization
- API response compression
- Horizontal scaling with load balancers

## 🛡️ Security

### API Security
- API key authentication
- Rate limiting
- Input validation and sanitization
- HTTPS encryption

### Data Security
- Encrypted data storage
- Secure model serialization
- Environment variable protection
- Access logging

## 📋 Troubleshooting

### Common Issues

#### Docker Issues
```bash
# Clean up containers
docker-compose down -v
docker system prune -f

# Rebuild from scratch
docker-compose build --no-cache
```

#### API Not Responding
```bash
# Check service status
docker-compose ps
docker-compose logs api

# Test direct connection
curl http://localhost:5000/health
```

#### Model Performance Issues
```bash
# Check model metrics
curl http://localhost:5000/metrics

# Retrain models
docker-compose exec api python -c "from src.models import train_model; train_model()"
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Guidelines
- Follow PEP 8 style guide
- Add unit tests for new features
- Update documentation
- Use meaningful commit messages

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Scikit-learn](https://scikit-learn.org/) for machine learning algorithms
- [Streamlit](https://streamlit.io/) for the interactive dashboard
- [Apache Airflow](https://airflow.apache.org/) for workflow orchestration
- [Flask](https://flask.palletsprojects.com/) for the REST API
- Smart meter data providers and IoT communities

## 📞 Support

- 📧 Email: support@smarthome-energy.com
- 💬 Discord: [Smart Home Community](https://discord.gg/smarthome)
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/smart-home-energy-predictor/issues)
- 📚 Documentation: [Wiki](https://github.com/yourusername/smart-home-energy-predictor/wiki)

---

**Made with ❤️ for sustainable energy management**