"""
Medicine Demand Forecasting - Flask Application
==============================================
A complete web application with government-style UI
"""

from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import random
import math
import json

app = Flask(__name__)

# =============================================================================
# MOCK DATA GENERATORS
# =============================================================================

def generate_hospitals():
    """Generate sample hospital data"""
    states = ['Maharashtra', 'Karnataka', 'Tamil Nadu', 'Gujarat', 'Rajasthan']
    tiers = ['PHC', 'CHC', 'District Hospital', 'Medical College']
    
    hospitals = []
    for i in range(15):
        state = random.choice(states)
        hospitals.append({
            'id': i + 1,
            'name': f"{['Civil', 'Government', 'District', 'General'][i % 4]} Hospital {['Central', 'North', 'South', 'East', 'West'][i % 5]}",
            'state': state,
            'district': f"{state} District {i % 5 + 1}",
            'tier': random.choice(tiers),
            'beds': random.choice([50, 100, 200, 500, 1000]),
            'status': random.choice(['Active', 'Active', 'Active', 'Maintenance'])
        })
    return hospitals

def generate_medicines():
    """Generate sample medicine data"""
    medicines = [
        {'id': 1, 'name': 'Paracetamol 500mg', 'category': 'Analgesic', 'unit': 'Tablets'},
        {'id': 2, 'name': 'Amoxicillin 250mg', 'category': 'Antibiotic', 'unit': 'Capsules'},
        {'id': 3, 'name': 'Metformin 500mg', 'category': 'Antidiabetic', 'unit': 'Tablets'},
        {'id': 4, 'name': 'Amlodipine 5mg', 'category': 'Antihypertensive', 'unit': 'Tablets'},
        {'id': 5, 'name': 'Omeprazole 20mg', 'category': 'Antacid', 'unit': 'Capsules'},
        {'id': 6, 'name': 'Cetirizine 10mg', 'category': 'Antihistamine', 'unit': 'Tablets'},
        {'id': 7, 'name': 'ORS Packets', 'category': 'Rehydration', 'unit': 'Sachets'},
        {'id': 8, 'name': 'Azithromycin 500mg', 'category': 'Antibiotic', 'unit': 'Tablets'},
        {'id': 9, 'name': 'Ibuprofen 400mg', 'category': 'NSAID', 'unit': 'Tablets'},
        {'id': 10, 'name': 'Doxycycline 100mg', 'category': 'Antibiotic', 'unit': 'Capsules'},
    ]
    
    for med in medicines:
        med['current_stock'] = random.randint(500, 10000)
        med['avg_daily_demand'] = random.randint(50, 300)
        med['days_of_stock'] = round(med['current_stock'] / med['avg_daily_demand'], 1)
        med['reorder_point'] = med['avg_daily_demand'] * 14
        med['status'] = 'Critical' if med['days_of_stock'] < 7 else ('Low' if med['days_of_stock'] < 14 else 'Adequate')
    
    return medicines

def generate_forecast(days=14):
    """Generate 14-day forecast data"""
    base = 150
    forecast = []
    
    for i in range(days):
        date = datetime.now() + timedelta(days=i)
        
        # Add seasonality
        multiplier = 1.0
        if date.weekday() >= 5:
            multiplier *= 0.8
        if date.month in [7, 8, 9]:
            multiplier *= 1.3
            
        demand = int(base * multiplier * random.uniform(0.85, 1.15))
        
        forecast.append({
            'date': date.strftime('%Y-%m-%d'),
            'day': date.strftime('%a'),
            'predicted_demand': demand,
            'lower_bound': int(demand * 0.85),
            'upper_bound': int(demand * 1.15),
            'confidence': round(random.uniform(88, 96), 1)
        })
    
    return forecast

def generate_alerts():
    """Generate system alerts"""
    alert_types = [
        {'type': 'CRITICAL', 'icon': '🚨', 'color': '#dc2626'},
        {'type': 'WARNING', 'icon': '⚠️', 'color': '#f59e0b'},
        {'type': 'INFO', 'icon': 'ℹ️', 'color': '#3b82f6'},
    ]
    
    alerts = [
        {'id': 1, 'type': 'CRITICAL', 'message': 'Paracetamol stock critically low at Civil Hospital Central', 'hospital': 'Civil Hospital Central', 'time': '2 hours ago'},
        {'id': 2, 'type': 'WARNING', 'message': 'ORS packets below reorder point at District Hospital North', 'hospital': 'District Hospital North', 'time': '5 hours ago'},
        {'id': 3, 'type': 'WARNING', 'message': 'Predicted demand spike for antibiotics next week', 'hospital': 'All Hospitals', 'time': '1 day ago'},
        {'id': 4, 'type': 'INFO', 'message': 'Weekly forecast updated successfully', 'hospital': 'System', 'time': '1 day ago'},
        {'id': 5, 'type': 'CRITICAL', 'message': 'Amoxicillin expiring in 15 days - 2000 units', 'hospital': 'General Hospital East', 'time': '3 hours ago'},
    ]
    
    return alerts

def generate_redistribution_plan():
    """Generate redistribution recommendations"""
    return [
        {'from': 'Government Hospital South', 'to': 'Civil Hospital Central', 'medicine': 'Paracetamol 500mg', 'quantity': 5000, 'distance': 45, 'urgency': 'CRITICAL', 'savings': 23000},
        {'from': 'District Hospital West', 'to': 'General Hospital East', 'medicine': 'ORS Packets', 'quantity': 2000, 'distance': 32, 'urgency': 'HIGH', 'savings': 15000},
        {'from': 'Medical College Hospital', 'to': 'PHC North', 'medicine': 'Amoxicillin 250mg', 'quantity': 1500, 'distance': 28, 'urgency': 'MEDIUM', 'savings': 12000},
    ]

def calculate_stats():
    """Calculate dashboard statistics"""
    return {
        'total_hospitals': 15,
        'active_hospitals': 14,
        'total_medicines': 10,
        'critical_alerts': 2,
        'warning_alerts': 3,
        'forecast_accuracy': 92.4,
        'stockout_rate': 2.1,
        'waste_reduction': 94.2,
        'potential_savings': 8500000,
        'redistribution_pending': 3
    }

# =============================================================================
# API ROUTES
# =============================================================================

@app.route('/api/stats')
def api_stats():
    return jsonify(calculate_stats())

@app.route('/api/hospitals')
def api_hospitals():
    return jsonify(generate_hospitals())

@app.route('/api/medicines')
def api_medicines():
    return jsonify(generate_medicines())

@app.route('/api/forecast')
def api_forecast():
    return jsonify(generate_forecast())

@app.route('/api/alerts')
def api_alerts():
    return jsonify(generate_alerts())

@app.route('/api/redistribution')
def api_redistribution():
    return jsonify(generate_redistribution_plan())

@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.json or {}
    medicine_id = data.get('medicine_id', 1)
    hospital_id = data.get('hospital_id', 1)
    
    forecast = generate_forecast()
    
    return jsonify({
        'medicine_id': medicine_id,
        'hospital_id': hospital_id,
        'forecast': forecast,
        'model_weights': {'arimax': 0.60, 'xgboost': 0.25, 'lstm': 0.15},
        'accuracy': 92.4
    })

# =============================================================================
# PAGE ROUTES
# =============================================================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/hospitals')
def hospitals():
    return render_template('hospitals.html')

@app.route('/inventory')
def inventory():
    return render_template('inventory.html')

@app.route('/forecast')
def forecast():
    return render_template('forecast.html')

@app.route('/redistribution')
def redistribution():
    return render_template('redistribution.html')

@app.route('/alerts')
def alerts():
    return render_template('alerts.html')

# =============================================================================
# RUN APP
# =============================================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🏥 Medicine Demand Forecasting System")
    print("="*60)
    print("\n🌐 Starting server at: http://127.0.0.1:5000")
    print("\n📊 Dashboard: http://127.0.0.1:5000")
    print("🏥 Hospitals: http://127.0.0.1:5000/hospitals")
    print("💊 Inventory: http://127.0.0.1:5000/inventory")
    print("📈 Forecast: http://127.0.0.1:5000/forecast")
    print("🔄 Redistribution: http://127.0.0.1:5000/redistribution")
    print("🚨 Alerts: http://127.0.0.1:5000/alerts")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=True, port=5000)
