// Application Data
const appData = {
    "current_prediction": {"consumption": 2.45, "cost": 0.29, "co2_impact": 1.23, "confidence": "High"},
    "hourly_forecast": [
        {"hour": 0, "consumption": 1.8, "solar": 0, "net": 1.8},
        {"hour": 1, "consumption": 1.6, "solar": 0, "net": 1.6},
        {"hour": 2, "consumption": 1.4, "solar": 0, "net": 1.4},
        {"hour": 3, "consumption": 1.3, "solar": 0, "net": 1.3},
        {"hour": 4, "consumption": 1.2, "solar": 0, "net": 1.2},
        {"hour": 5, "consumption": 1.4, "solar": 0, "net": 1.4},
        {"hour": 6, "consumption": 2.1, "solar": 0.1, "net": 2.0},
        {"hour": 7, "consumption": 2.8, "solar": 0.5, "net": 2.3},
        {"hour": 8, "consumption": 2.6, "solar": 1.2, "net": 1.4},
        {"hour": 9, "consumption": 2.2, "solar": 1.8, "net": 0.4},
        {"hour": 10, "consumption": 2.0, "solar": 2.3, "net": -0.3},
        {"hour": 11, "consumption": 2.1, "solar": 2.7, "net": -0.6},
        {"hour": 12, "consumption": 2.3, "solar": 2.9, "net": -0.6},
        {"hour": 13, "consumption": 2.2, "solar": 2.8, "net": -0.6},
        {"hour": 14, "consumption": 2.1, "solar": 2.5, "net": -0.4},
        {"hour": 15, "consumption": 2.3, "solar": 2.1, "net": 0.2},
        {"hour": 16, "consumption": 2.6, "solar": 1.6, "net": 1.0},
        {"hour": 17, "consumption": 3.2, "solar": 0.8, "net": 2.4},
        {"hour": 18, "consumption": 3.8, "solar": 0.3, "net": 3.5},
        {"hour": 19, "consumption": 4.2, "solar": 0, "net": 4.2},
        {"hour": 20, "consumption": 3.9, "solar": 0, "net": 3.9},
        {"hour": 21, "consumption": 3.4, "solar": 0, "net": 3.4},
        {"hour": 22, "consumption": 2.8, "solar": 0, "net": 2.8},
        {"hour": 23, "consumption": 2.2, "solar": 0, "net": 2.2}
    ],
    "appliance_breakdown": {"hvac": 35, "water_heater": 25, "lighting": 15, "kitchen": 10, "entertainment": 8, "others": 7},
    "optimization_tips": [
        {"title": "Peak Load Shifting", "description": "Move high-energy appliances to off-peak hours (10 PM - 6 AM)", "savings": "15-25%", "priority": "High"},
        {"title": "HVAC Optimization", "description": "Adjust thermostat by 2°C during peak hours", "savings": "10-15%", "priority": "High"},
        {"title": "Solar Maximization", "description": "Run dishwasher and laundry during peak solar hours", "savings": "20-30%", "priority": "Medium"},
        {"title": "Smart Water Heating", "description": "Schedule water heater during off-peak periods", "savings": "8-12%", "priority": "Medium"}
    ],
    "monthly_trends": [
        {"month": "Jan", "consumption": 185, "cost": 22.1},
        {"month": "Feb", "consumption": 168, "cost": 20.2},
        {"month": "Mar", "consumption": 156, "cost": 18.7},
        {"month": "Apr", "consumption": 142, "cost": 17.0},
        {"month": "May", "consumption": 138, "cost": 16.6},
        {"month": "Jun", "consumption": 145, "cost": 17.4},
        {"month": "Jul", "consumption": 162, "cost": 19.4},
        {"month": "Aug", "consumption": 158, "cost": 18.9},
        {"month": "Sep", "consumption": 148, "cost": 17.8},
        {"month": "Oct", "consumption": 152, "cost": 18.2},
        {"month": "Nov", "consumption": 167, "cost": 20.0},
        {"month": "Dec", "consumption": 178, "cost": 21.4}
    ],
    "efficiency_metrics": {"current_score": 82, "monthly_avg": 78, "co2_saved": 156.7, "solar_generated": 1250.5}
};

// Global variables for charts
let forecastChart, applianceChart, trendsChart;

// DOM Elements
const elements = {
    currentTime: document.getElementById('currentTime'),
    temperature: document.getElementById('temperature'),
    humidity: document.getElementById('humidity'),
    hourOfDay: document.getElementById('hourOfDay'),
    dayType: document.getElementById('dayType'),
    solarPanels: document.getElementById('solarPanels'),
    applianceUsage: document.getElementById('applianceUsage'),
    predictBtn: document.getElementById('predictBtn'),
    tempValue: document.getElementById('tempValue'),
    humidityValue: document.getElementById('humidityValue'),
    hourValue: document.getElementById('hourValue'),
    predictedConsumption: document.getElementById('predictedConsumption'),
    estimatedCost: document.getElementById('estimatedCost'),
    co2Impact: document.getElementById('co2Impact'),
    confidence: document.getElementById('confidence'),
    todayConsumption: document.getElementById('todayConsumption'),
    currentCost: document.getElementById('currentCost'),
    solarGeneration: document.getElementById('solarGeneration'),
    co2Saved: document.getElementById('co2Saved'),
    thermostat: document.getElementById('thermostat'),
    thermostatValue: document.getElementById('thermostatValue'),
    efficiencyScore: document.getElementById('efficiencyScore'),
    recommendationsGrid: document.getElementById('recommendationsGrid')
};

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeDateTime();
    initializeRangeSliders();
    initializeCharts();
    initializeEventListeners();
    initializeRecommendations();
    updateMetrics();
    setInterval(updateDateTime, 1000);
});

// Date and Time Functions
function initializeDateTime() {
    updateDateTime();
    // Set current hour as default
    const currentHour = new Date().getHours();
    elements.hourOfDay.value = currentHour;
    elements.hourValue.textContent = formatHour(currentHour);
}

function updateDateTime() {
    const now = new Date();
    const options = {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    elements.currentTime.textContent = now.toLocaleDateString('en-US', options);
}

function formatHour(hour) {
    return `${hour.toString().padStart(2, '0')}:00`;
}

// Range Slider Initialization
function initializeRangeSliders() {
    elements.temperature.addEventListener('input', function() {
        elements.tempValue.textContent = `${this.value}°C`;
        updatePrediction();
    });

    elements.humidity.addEventListener('input', function() {
        elements.humidityValue.textContent = `${this.value}%`;
        updatePrediction();
    });

    elements.hourOfDay.addEventListener('input', function() {
        elements.hourValue.textContent = formatHour(parseInt(this.value));
        updatePrediction();
    });

    elements.thermostat.addEventListener('input', function() {
        elements.thermostatValue.textContent = `${this.value}°C`;
        updateEfficiencyScore();
    });

    // Initialize values
    elements.tempValue.textContent = `${elements.temperature.value}°C`;
    elements.humidityValue.textContent = `${elements.humidity.value}%`;
    elements.hourValue.textContent = formatHour(parseInt(elements.hourOfDay.value));
    elements.thermostatValue.textContent = `${elements.thermostat.value}°C`;
}

// Event Listeners
function initializeEventListeners() {
    elements.predictBtn.addEventListener('click', updatePrediction);
    elements.dayType.addEventListener('change', updatePrediction);
    elements.solarPanels.addEventListener('change', updatePrediction);
    elements.applianceUsage.addEventListener('change', updatePrediction);

    // Smart controls event listeners
    document.getElementById('smartMode').addEventListener('change', function() {
        if (this.checked) {
            enableSmartMode();
        } else {
            disableSmartMode();
        }
    });

    // Appliance controls
    document.getElementById('hvacToggle').addEventListener('change', updateApplianceChart);
    document.getElementById('waterHeaterToggle').addEventListener('change', updateApplianceChart);
    document.getElementById('lightingToggle').addEventListener('change', updateApplianceChart);
}

// Prediction Functions
function updatePrediction() {
    const inputs = {
        temperature: parseFloat(elements.temperature.value),
        humidity: parseFloat(elements.humidity.value),
        hour: parseInt(elements.hourOfDay.value),
        dayType: elements.dayType.value,
        solarPanels: elements.solarPanels.checked,
        applianceUsage: elements.applianceUsage.value
    };

    const prediction = calculatePrediction(inputs);
    updatePredictionDisplay(prediction);
}

function calculatePrediction(inputs) {
    // Base consumption from hourly forecast
    const baseConsumption = appData.hourly_forecast[inputs.hour].consumption;
    
    // Temperature factor (heating/cooling load)
    let tempFactor = 1.0;
    if (inputs.temperature < 18 || inputs.temperature > 26) {
        tempFactor = 1.0 + Math.abs(inputs.temperature - 22) * 0.05;
    }

    // Humidity factor
    const humidityFactor = 1.0 + (Math.abs(inputs.humidity - 50) * 0.002);

    // Day type factor
    const dayTypeFactor = inputs.dayType === 'weekend' ? 1.15 : 1.0;

    // Appliance usage factor
    const applianceFactors = {
        'low': 0.8,
        'medium': 1.0,
        'high': 1.3
    };
    const applianceFactor = applianceFactors[inputs.applianceUsage];

    // Calculate consumption
    let consumption = baseConsumption * tempFactor * humidityFactor * dayTypeFactor * applianceFactor;

    // Solar offset
    let solarGeneration = 0;
    if (inputs.solarPanels) {
        solarGeneration = appData.hourly_forecast[inputs.hour].solar;
        consumption = Math.max(0, consumption - solarGeneration);
    }

    // Calculate cost (time-of-use pricing)
    const peakHours = [17, 18, 19, 20];
    const rate = peakHours.includes(inputs.hour) ? 0.15 : 0.08;
    const cost = consumption * rate;

    // Calculate CO2 impact
    const co2Factor = 0.5; // kg CO2 per kWh
    const co2Impact = consumption * co2Factor;

    // Confidence calculation
    const factors = [tempFactor, humidityFactor, dayTypeFactor, applianceFactor];
    const variance = factors.reduce((sum, factor) => sum + Math.pow(factor - 1, 2), 0) / factors.length;
    const confidence = variance < 0.1 ? 'High' : variance < 0.3 ? 'Medium' : 'Low';

    return {
        consumption: Math.round(consumption * 100) / 100,
        cost: Math.round(cost * 100) / 100,
        co2_impact: Math.round(co2Impact * 100) / 100,
        confidence: confidence
    };
}

function updatePredictionDisplay(prediction) {
    elements.predictedConsumption.textContent = `${prediction.consumption} kWh`;
    elements.estimatedCost.textContent = `$${prediction.cost}`;
    elements.co2Impact.textContent = `${prediction.co2_impact} kg`;
    
    // Update confidence status
    elements.confidence.textContent = prediction.confidence;
    elements.confidence.className = `status status--${prediction.confidence.toLowerCase() === 'high' ? 'success' : prediction.confidence.toLowerCase() === 'medium' ? 'warning' : 'error'}`;
    
    // Update metrics
    elements.todayConsumption.textContent = `${prediction.consumption} kWh`;
    elements.currentCost.textContent = `$${prediction.cost}`;
}

// Chart Initialization
function initializeCharts() {
    initializeForecastChart();
    initializeApplianceChart();
    initializeTrendsChart();
}

function initializeForecastChart() {
    const ctx = document.getElementById('forecastChart').getContext('2d');
    
    forecastChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: appData.hourly_forecast.map(item => `${item.hour.toString().padStart(2, '0')}:00`),
            datasets: [
                {
                    label: 'Energy Consumption',
                    data: appData.hourly_forecast.map(item => item.consumption),
                    borderColor: '#1FB8CD',
                    backgroundColor: 'rgba(31, 184, 205, 0.1)',
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Solar Generation',
                    data: appData.hourly_forecast.map(item => item.solar),
                    borderColor: '#FFC185',
                    backgroundColor: 'rgba(255, 193, 133, 0.3)',
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Net Consumption',
                    data: appData.hourly_forecast.map(item => item.net),
                    borderColor: '#B4413C',
                    backgroundColor: 'rgba(180, 65, 60, 0.1)',
                    fill: false,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Hour of Day'
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Energy (kWh)'
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

function initializeApplianceChart() {
    const ctx = document.getElementById('applianceChart').getContext('2d');
    
    applianceChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['HVAC', 'Water Heater', 'Lighting', 'Kitchen', 'Entertainment', 'Others'],
            datasets: [{
                data: [
                    appData.appliance_breakdown.hvac,
                    appData.appliance_breakdown.water_heater,
                    appData.appliance_breakdown.lighting,
                    appData.appliance_breakdown.kitchen,
                    appData.appliance_breakdown.entertainment,
                    appData.appliance_breakdown.others
                ],
                backgroundColor: [
                    '#1FB8CD',
                    '#FFC185',
                    '#B4413C',
                    '#ECEBD5',
                    '#5D878F',
                    '#DB4545'
                ],
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ' + context.parsed + '%';
                        }
                    }
                }
            }
        }
    });
}

function initializeTrendsChart() {
    const ctx = document.getElementById('trendsChart').getContext('2d');
    
    trendsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: appData.monthly_trends.map(item => item.month),
            datasets: [
                {
                    label: 'Consumption (kWh)',
                    data: appData.monthly_trends.map(item => item.consumption),
                    backgroundColor: '#1FB8CD',
                    yAxisID: 'y'
                },
                {
                    label: 'Cost ($)',
                    data: appData.monthly_trends.map(item => item.cost),
                    backgroundColor: '#FFC185',
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Month'
                    }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Consumption (kWh)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Cost ($)'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                }
            }
        }
    });
}

// Recommendations
function initializeRecommendations() {
    const grid = elements.recommendationsGrid;
    grid.innerHTML = '';

    appData.optimization_tips.forEach(tip => {
        const card = document.createElement('div');
        card.className = 'recommendation-card';
        
        card.innerHTML = `
            <div class="recommendation-header">
                <h4 class="recommendation-title">${tip.title}</h4>
                <span class="priority-badge priority-${tip.priority.toLowerCase()}">${tip.priority}</span>
            </div>
            <p class="recommendation-description">${tip.description}</p>
            <div class="savings-amount">Potential Savings: ${tip.savings}</div>
        `;
        
        grid.appendChild(card);
    });
}

// Smart Controls
function enableSmartMode() {
    // Auto-adjust thermostat based on time of day
    const currentHour = new Date().getHours();
    let targetTemp = 22;
    
    if (currentHour >= 22 || currentHour <= 6) {
        targetTemp = 20; // Night mode
    } else if (currentHour >= 9 && currentHour <= 17) {
        targetTemp = 24; // Day mode (if away)
    }
    
    elements.thermostat.value = targetTemp;
    elements.thermostatValue.textContent = `${targetTemp}°C`;
    
    // Enable other smart features
    document.getElementById('waterHeaterSchedule').checked = true;
    document.getElementById('lightingAutomation').checked = true;
    
    updateEfficiencyScore();
}

function disableSmartMode() {
    // Reset to manual control
    elements.thermostat.value = 22;
    elements.thermostatValue.textContent = '22°C';
    
    updateEfficiencyScore();
}

// Appliance Controls
function updateApplianceChart() {
    const hvacOn = document.getElementById('hvacToggle').checked;
    const waterHeaterOn = document.getElementById('waterHeaterToggle').checked;
    const lightingOn = document.getElementById('lightingToggle').checked;

    // Recalculate breakdown based on toggles
    let breakdown = { ...appData.appliance_breakdown };
    
    if (!hvacOn) breakdown.hvac = 0;
    if (!waterHeaterOn) breakdown.water_heater = 0;
    if (!lightingOn) breakdown.lighting = 0;

    // Update chart data
    applianceChart.data.datasets[0].data = [
        breakdown.hvac,
        breakdown.water_heater,
        breakdown.lighting,
        breakdown.kitchen,
        breakdown.entertainment,
        breakdown.others
    ];
    
    applianceChart.update();
}

// Metrics and Efficiency
function updateMetrics() {
    elements.todayConsumption.textContent = `${appData.current_prediction.consumption} kWh`;
    elements.currentCost.textContent = `$${appData.current_prediction.cost}`;
    elements.solarGeneration.textContent = `${appData.efficiency_metrics.solar_generated} kWh`;
    elements.co2Saved.textContent = `${appData.efficiency_metrics.co2_saved} kg`;
    elements.efficiencyScore.textContent = appData.efficiency_metrics.current_score;
}

function updateEfficiencyScore() {
    let score = appData.efficiency_metrics.current_score;
    
    // Adjust score based on smart controls
    const smartModeActive = document.getElementById('smartMode').checked;
    const thermostatTemp = parseInt(elements.thermostat.value);
    
    if (smartModeActive) {
        score += 5;
    }
    
    // Temperature efficiency
    if (thermostatTemp >= 20 && thermostatTemp <= 24) {
        score += 3;
    } else {
        score -= Math.abs(thermostatTemp - 22) * 2;
    }
    
    // Cap the score
    score = Math.max(0, Math.min(100, score));
    
    elements.efficiencyScore.textContent = Math.round(score);
    
    // Update score color based on value
    const scoreElement = elements.efficiencyScore;
    if (score >= 80) {
        scoreElement.style.color = '#10b981';
    } else if (score >= 60) {
        scoreElement.style.color = '#f59e0b';
    } else {
        scoreElement.style.color = '#ef4444';
    }
}

// Utility Functions
function addLoadingState(element) {
    element.classList.add('loading');
}

function removeLoadingState(element) {
    element.classList.remove('loading');
}

// Initial prediction update
setTimeout(() => {
    updatePrediction();
}, 100);