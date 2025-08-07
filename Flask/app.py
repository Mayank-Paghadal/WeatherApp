import os
from flask import Flask, render_template, request, redirect, url_for
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv('OPENWEATHERMAP_API_KEY')
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/weather', methods=['GET', 'POST'])
def get_weather():
    if request.method == 'POST':
        city = request.form['city']
    else:
        city = request.args.get('city')
    
    if not city:
        return redirect(url_for('index'))
    
    params = {
        'q': city,
        'appid': API_KEY,
        'units': 'metric'  
    }
    
    try:
        response = requests.get(BASE_URL, params=params)
        response.raise_for_status()
        weather_data = response.json()
        
        if weather_data.get('cod') != 200:
            error_message = weather_data.get('message', 'Unknown error occurred')
            return render_template('index.html', error=error_message)
        
        weather = {
            'city': weather_data['name'],
            'country': weather_data['sys']['country'],
            'temp': weather_data['main']['temp'],
            'feels_like': weather_data['main']['feels_like'],
            'description': weather_data['weather'][0]['description'].capitalize(),
            'icon': weather_data['weather'][0]['icon'],
            'humidity': weather_data['main']['humidity'],
            'wind_speed': weather_data['wind']['speed'],
            'pressure': weather_data['main']['pressure'],
        }
        
        return render_template('weather.html', weather=weather)
    
    except requests.exceptions.RequestException as e:
        return render_template('index.html', error="Error fetching weather data")
    except (KeyError, IndexError):
        return render_template('index.html', error="Invalid weather data received")

if __name__ == '__main__':
    app.run(debug=True)