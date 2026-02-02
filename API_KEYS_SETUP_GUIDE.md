# API Keys Setup Guide

Complete guide to setting up all 6 APIs required for the Medicine Demand Forecasting system.

---

## Quick Reference

| API | Cost | Setup Time | Priority |
|-----|------|------------|----------|
| OpenWeather | FREE (1000/day) | 5 min | ⭐⭐⭐ |
| OpenCage | FREE (2500/day) | 5 min | ⭐⭐⭐ |
| WHO Data Hub | FREE (unlimited) | 0 min | ⭐⭐⭐ |
| Google Maps | PAID ($200 credit) | 10 min | ⭐⭐ |
| IDSP | FREE (gov) | 2-4 weeks | ⭐⭐⭐ |
| Twilio | OPTIONAL ($15 trial) | 5 min | ⭐ |

---

## 1. OpenWeather API (FREE)

### Purpose
- Temperature and humidity patterns
- 5-day weather forecasts
- Seasonal illness correlation

### Setup Steps

1. **Go to** [https://openweathermap.org/api](https://openweathermap.org/api)

2. **Create Account**
   - Click "Sign Up"
   - Enter email and password
   - Verify email

3. **Get API Key**
   - Go to "API Keys" tab
   - Copy your default key or create new one
   - Key format: `abc123def456ghi789`

4. **Test Your Key**
```bash
curl "https://api.openweathermap.org/data/2.5/weather?q=Mumbai&appid=YOUR_API_KEY"
```

### Rate Limits
- Free: 1,000 calls/day, 60 calls/minute
- Paid: Starts at $40/month for 100K calls

### Usage in Code
```python
import requests
import os

OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')

def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }
    response = requests.get(url, params=params)
    return response.json()

def get_forecast(lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }
    return requests.get(url, params=params).json()
```

---

## 2. OpenCage Geocoding API (FREE)

### Purpose
- Convert hospital addresses to coordinates
- Reverse geocoding for location services
- District/state identification

### Setup Steps

1. **Go to** [https://opencagedata.com/](https://opencagedata.com/)

2. **Create Account**
   - Click "Sign Up for FREE"
   - Enter details
   - Verify email

3. **Get API Key**
   - Dashboard → API Key
   - Copy key (format: `abc123abc123abc123abc123abc123ab`)

4. **Test Your Key**
```bash
curl "https://api.opencagedata.com/geocode/v1/json?q=AIIMS+Delhi&key=YOUR_API_KEY"
```

### Rate Limits
- Free: 2,500 calls/day
- Paid: From $50/month for 10K/day

### Usage in Code
```python
OPENCAGE_API_KEY = os.getenv('OPENCAGE_API_KEY')

def geocode_address(address):
    url = "https://api.opencagedata.com/geocode/v1/json"
    params = {
        "q": address,
        "key": OPENCAGE_API_KEY,
        "countrycode": "in",
        "limit": 1
    }
    response = requests.get(url, params=params).json()
    
    if response['results']:
        geo = response['results'][0]['geometry']
        return {
            'lat': geo['lat'],
            'lng': geo['lng'],
            'formatted': response['results'][0]['formatted']
        }
    return None

def reverse_geocode(lat, lng):
    url = "https://api.opencagedata.com/geocode/v1/json"
    params = {
        "q": f"{lat},{lng}",
        "key": OPENCAGE_API_KEY
    }
    response = requests.get(url, params=params).json()
    
    if response['results']:
        components = response['results'][0]['components']
        return {
            'district': components.get('state_district', ''),
            'state': components.get('state', ''),
            'country': components.get('country', '')
        }
    return None
```

---

## 3. WHO Global Health Observatory API (FREE)

### Purpose
- Global disease outbreak data
- Epidemiological indicators
- Health statistics by country

### Setup Steps

**No API key required!** The WHO GHO API is open access.

### API Endpoints
```
Base URL: https://ghoapi.azureedge.net/api/
```

### Available Indicators (Examples)
| Code | Description |
|------|-------------|
| WHOSIS_000001 | Life expectancy at birth |
| WHS4_100 | Malaria cases |
| RS_198 | Tuberculosis incidence |
| NCD_BMI_30A | Obesity prevalence |

### Usage in Code
```python
WHO_API_BASE = "https://ghoapi.azureedge.net/api/"

def get_who_indicators():
    """Get list of all available indicators"""
    url = f"{WHO_API_BASE}Indicator"
    return requests.get(url).json()

def get_disease_data(indicator_code, country="IND"):
    """Get specific health indicator data for India"""
    url = f"{WHO_API_BASE}{indicator_code}"
    params = {"$filter": f"SpatialDim eq '{country}'"}
    return requests.get(url, params=params).json()

def get_malaria_cases():
    return get_disease_data("WHS4_100", "IND")

def get_tb_incidence():
    return get_disease_data("RS_198", "IND")
```

### Example Response
```json
{
  "value": [
    {
      "Id": 123456,
      "IndicatorCode": "WHS4_100",
      "SpatialDim": "IND",
      "TimeDim": 2022,
      "Value": "5234",
      "NumericValue": 5234.0
    }
  ]
}
```

---

## 4. Google Maps Distance Matrix API (PAID)

### Purpose
- Calculate distances between hospitals
- Route optimization for redistribution
- Travel time estimation

### Setup Steps

1. **Go to** [https://console.cloud.google.com/](https://console.cloud.google.com/)

2. **Create Project**
   - Click "Select Project" → "New Project"
   - Name: "MedicineForecast"

3. **Enable API**
   - Go to "APIs & Services" → "Library"
   - Search "Distance Matrix API"
   - Click "Enable"

4. **Create API Key**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "API Key"
   - Copy key

5. **Set Up Billing**
   - Go to Billing → Add payment method
   - You get $200 free credit for 90 days

6. **Restrict API Key (Important!)**
   - Edit API key
   - Under "API restrictions", select "Distance Matrix API"
   - Under "Application restrictions", set IP or HTTP referrer

### Pricing
- First $200/month free
- ~$5 per 1000 requests after that

### Usage in Code
```python
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY')

def calculate_distance(origins, destinations):
    """
    Calculate distance between hospitals
    origins: "lat,lng" or "address"
    destinations: "lat,lng" or "address"
    """
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    params = {
        "origins": origins,
        "destinations": destinations,
        "key": GOOGLE_MAPS_API_KEY,
        "units": "metric"
    }
    response = requests.get(url, params=params).json()
    
    if response['status'] == 'OK':
        element = response['rows'][0]['elements'][0]
        return {
            'distance_km': element['distance']['value'] / 1000,
            'duration_mins': element['duration']['value'] / 60
        }
    return None

def calculate_distances_batch(hospital_list):
    """Calculate distance matrix for multiple hospitals"""
    origins = "|".join([f"{h['lat']},{h['lng']}" for h in hospital_list])
    destinations = origins
    
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    params = {
        "origins": origins,
        "destinations": destinations,
        "key": GOOGLE_MAPS_API_KEY
    }
    return requests.get(url, params=params).json()
```

---

## 5. IDSP (Integrated Disease Surveillance Programme)

### Purpose
- India-specific disease outbreak data
- Weekly epidemiological reports
- State and district level surveillance

### About IDSP
The Integrated Disease Surveillance Programme is under India's Ministry of Health and Family Welfare. It tracks:
- Acute Diarrheal Diseases
- Malaria, Dengue, Chikungunya
- Acute Respiratory Infections
- Typhoid, Cholera
- Unusual health events

### Registration Process

1. **Official Website**: [https://idsp.nic.in/](https://idsp.nic.in/)

2. **For Government Projects**
   - Write to: idsp-mohfw@nic.in
   - Include project proposal
   - Wait for approval (2-4 weeks)

3. **Alternative - Use Published Data**
   - Weekly Outbreak Reports: [https://idsp.nic.in/index4.php?lang=1&level=0&linkid=406&lid=3689](https://idsp.nic.in/index4.php?lang=1&level=0&linkid=406&lid=3689)
   - These can be scraped/downloaded manually

### Simulated Implementation
```python
# Since IDSP requires registration, use mock data for development

IDSP_DISEASES = [
    'acute_diarrheal_disease',
    'malaria',
    'dengue',
    'chikungunya',
    'acute_respiratory_infection',
    'typhoid',
    'viral_hepatitis'
]

def get_idsp_data_mock(state, district, disease, date_from, date_to):
    """
    Mock IDSP data for development
    Replace with actual API when registration complete
    """
    import random
    from datetime import datetime, timedelta
    
    data = []
    current = datetime.strptime(date_from, '%Y-%m-%d')
    end = datetime.strptime(date_to, '%Y-%m-%d')
    
    while current <= end:
        data.append({
            'date': current.strftime('%Y-%m-%d'),
            'state': state,
            'district': district,
            'disease': disease,
            'cases': random.randint(10, 500),
            'deaths': random.randint(0, 5)
        })
        current += timedelta(days=7)  # Weekly data
    
    return data

# Future actual implementation
def get_idsp_data_actual(api_key, state, district, disease):
    """
    Actual IDSP API call (when registered)
    """
    # url = "https://idsp.nic.in/api/v1/surveillance"
    # headers = {"Authorization": f"Bearer {api_key}"}
    # params = {...}
    # return requests.get(url, headers=headers, params=params).json()
    pass
```

---

## 6. Twilio SMS API (OPTIONAL)

### Purpose
- Send SMS alerts to hospital staff
- Critical stockout notifications
- Outbreak warnings

### Setup Steps

1. **Go to** [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)

2. **Create Account**
   - Sign up with email
   - Verify phone number

3. **Get Credentials**
   - Dashboard shows:
     - Account SID: `AC...`
     - Auth Token: `...`
   - Phone Numbers → Buy a Number (free trial includes one)

4. **Trial Limitations**
   - Can only send to verified numbers
   - Messages have "[Twilio Trial]" prefix
   - $15.50 trial credit included

### Usage in Code
```python
from twilio.rest import Client

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')

def send_sms_alert(to_number, message):
    """Send SMS alert to hospital staff"""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=to_number
        )
        
        return {
            'success': True,
            'message_sid': message.sid
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def send_stockout_alert(hospital_name, medicine_name, phone):
    message = f"⚠️ CRITICAL: {medicine_name} stock LOW at {hospital_name}. Immediate action required. - MedForecast System"
    return send_sms_alert(phone, message)

def send_outbreak_alert(disease, region, severity, phone):
    message = f"🚨 OUTBREAK ALERT: {disease} {severity} in {region}. Prepare additional supplies. - MedForecast System"
    return send_sms_alert(phone, message)
```

---

## Environment Variables Template

Create a `.env` file in your project root:

```env
# ==============================================
# Medicine Demand Forecasting - Environment Variables
# ==============================================

# Application
FLASK_ENV=development
SECRET_KEY=your-secret-key-here-change-in-production

# Database
DATABASE_URL=postgresql://username:password@localhost:5432/medicine_forecast

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0

# ==============================================
# API KEYS
# ==============================================

# OpenWeather (FREE - https://openweathermap.org/api)
OPENWEATHER_API_KEY=your_openweather_api_key_here

# OpenCage Geocoding (FREE - https://opencagedata.com/)
OPENCAGE_API_KEY=your_opencage_api_key_here

# Google Maps (PAID - https://console.cloud.google.com/)
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here

# Twilio SMS (OPTIONAL - https://www.twilio.com/)
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# IDSP (Requires government registration)
IDSP_API_KEY=your_idsp_api_key_when_registered

# ==============================================
# ML MODEL SETTINGS
# ==============================================

# Ensemble Weights
ARIMAX_WEIGHT=0.60
XGBOOST_WEIGHT=0.25
LSTM_WEIGHT=0.15

# Forecast Settings
FORECAST_DAYS=14
CONFIDENCE_LEVEL=0.95
```

---

## Security Best Practices

### 1. Never Commit API Keys
```gitignore
# Add to .gitignore
.env
.env.local
.env.production
*.pem
secrets/
```

### 2. Use Environment Variables
```python
import os
from dotenv import load_dotenv

load_dotenv()  # Load from .env file

# Access keys
api_key = os.getenv('OPENWEATHER_API_KEY')
if not api_key:
    raise ValueError("OPENWEATHER_API_KEY not set!")
```

### 3. Restrict API Key Access
- OpenWeather: No restrictions available on free tier
- Google Maps: Restrict by IP address or HTTP referrer
- Twilio: Use API Key tokens instead of main auth token

### 4. Rotate Keys Regularly
- Set calendar reminders for quarterly key rotation
- Update all deployments when rotating

### 5. Monitor Usage
- Set up billing alerts on Google Cloud
- Check OpenWeather dashboard for unusual activity
- Review Twilio logs for unexpected messages

---

## Cost Estimation at Scale

### 5,000 Hospitals Deployment

| API | Monthly Calls | Cost |
|-----|---------------|------|
| OpenWeather | 150,000 | $0 (with caching) |
| OpenCage | 50,000 | $100 |
| Google Maps | 100,000 | $400 |
| Twilio SMS | 50,000 | $750 |
| **Total** | - | **~₹1,00,000/month** |

### Cost Optimization Tips

1. **Cache Weather Data**
   - Weather doesn't change every minute
   - Cache for 3-6 hours
   ```python
   from functools import lru_cache
   import time
   
   @lru_cache(maxsize=1000)
   def get_cached_weather(city, hour):
       # hour changes every hour, invalidating cache
       return get_weather(city)
   
   current_hour = int(time.time() / 3600)
   weather = get_cached_weather("Mumbai", current_hour)
   ```

2. **Batch Geocoding**
   - Geocode once, store in database
   - Only re-geocode if address changes

3. **Use Haversine for Simple Distance**
   - Google Maps only for actual driving routes
   - Haversine formula for straight-line distance (free!)

4. **SMS Tiers**
   - Critical only: SMS
   - High: Email + Dashboard
   - Medium/Low: Dashboard only

---

## Troubleshooting

### OpenWeather
**Error**: `401 Unauthorized`
- API key not activated (wait 10 min after creation)
- Key copied incorrectly (check for extra spaces)

### OpenCage
**Error**: `402 Payment Required`
- Exceeded daily limit
- Upgrade to paid or wait 24 hours

### Google Maps
**Error**: `REQUEST_DENIED`
- API not enabled for project
- Billing not set up
- Key restricted incorrectly

### Twilio
**Error**: `Unable to create record`
- Trial: Only verified numbers can receive
- Check phone number format (+country code)

---

## Quick Test Script

```python
#!/usr/bin/env python3
"""
Test all API connections
Run: python test_apis.py
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_openweather():
    key = os.getenv('OPENWEATHER_API_KEY')
    if not key:
        return "❌ OPENWEATHER_API_KEY not set"
    
    url = f"https://api.openweathermap.org/data/2.5/weather?q=Mumbai&appid={key}"
    r = requests.get(url)
    return "✅ OpenWeather OK" if r.status_code == 200 else f"❌ OpenWeather: {r.status_code}"

def test_opencage():
    key = os.getenv('OPENCAGE_API_KEY')
    if not key:
        return "❌ OPENCAGE_API_KEY not set"
    
    url = f"https://api.opencagedata.com/geocode/v1/json?q=Delhi&key={key}"
    r = requests.get(url)
    return "✅ OpenCage OK" if r.status_code == 200 else f"❌ OpenCage: {r.status_code}"

def test_who():
    url = "https://ghoapi.azureedge.net/api/Indicator?$top=1"
    r = requests.get(url)
    return "✅ WHO API OK" if r.status_code == 200 else f"❌ WHO API: {r.status_code}"

def test_google_maps():
    key = os.getenv('GOOGLE_MAPS_API_KEY')
    if not key:
        return "⚠️ GOOGLE_MAPS_API_KEY not set (optional)"
    
    url = f"https://maps.googleapis.com/maps/api/distancematrix/json?origins=Delhi&destinations=Mumbai&key={key}"
    r = requests.get(url)
    data = r.json()
    return "✅ Google Maps OK" if data.get('status') == 'OK' else f"❌ Google Maps: {data.get('status')}"

if __name__ == "__main__":
    print("\n🔑 API Connection Test\n" + "="*40)
    print(test_openweather())
    print(test_opencage())
    print(test_who())
    print(test_google_maps())
    print("="*40 + "\n")
```

---

## Next Steps

1. ✅ Create `.env` file from template
2. ✅ Get OpenWeather API key (5 min)
3. ✅ Get OpenCage API key (5 min)
4. ⏳ Register with IDSP (start now, takes weeks)
5. ⏳ Set up Google Cloud if needed for maps
6. ✅ Run test script to verify connections

---

*API setup complete! Now proceed to `quick_start_implementation.py`*
