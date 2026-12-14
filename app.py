
from flask import Flask, request, jsonify, render_template
from database import create_database
import sqlite3

app = Flask(__name__)

# Create database
create_database()


# POST API - Receive sensor data
@app.route('/api/sensor-data', methods=['POST'])
def receive_sensor_data():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Valid JSON object is required"}), 400

    device_id = data.get('device_id')
    temperature = data.get('temperature')
    humidity = data.get('humidity')

    # Validate device ID
    if not isinstance(device_id, str) or not device_id.strip():
        return jsonify({"error": "Valid device ID is required"}), 400

    device_id = device_id.strip()

    # Check required fields
    if temperature is None or humidity is None:
        return jsonify({"error": "All fields are required"}), 400

    # Validate numeric values
    if isinstance(temperature, bool) or isinstance(humidity, bool):
        return jsonify({"error": "Temperature and humidity must be numbers"}), 400

    try:
        temperature = float(temperature)
        humidity = float(humidity)
    except (ValueError, TypeError):
        return jsonify({"error": "Temperature and humidity must be numbers"}), 400

    # Validate temperature range
    if not -50 <= temperature <= 100:
        return jsonify({"error": "Invalid temperature value"}), 400

    # Validate humidity range
    if not 0 <= humidity <= 100:
        return jsonify({"error": "Invalid humidity value"}), 400

    # Store data in database
    conn = sqlite3.connect("sensor_data.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sensor_readings
        (device_id, temperature, humidity)
        VALUES (?, ?, ?)
    """, (device_id, temperature, humidity))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Sensor data stored successfully",
        "device_id": device_id,
        "temperature": temperature,
        "humidity": humidity
    }), 201


# GET API - Retrieve all sensor readings
@app.route('/api/sensor-data', methods=['GET'])
def get_sensor_data():

    conn = sqlite3.connect("sensor_data.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sensor_readings")

    readings = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return jsonify({
        "total_records": len(readings),
        "sensor_readings": readings
    }), 200


# GET API - Retrieve readings for a specific device
# GET API - Retrieve readings for a specific device
@app.route('/api/sensor-data/<device_id>', methods=['GET'])
def get_device_data(device_id):

    conn = sqlite3.connect("sensor_data.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM sensor_readings WHERE device_id = ?",
        (device_id,)
    )

    readings = [dict(row) for row in cursor.fetchall()]

    conn.close()

    if not readings:
        return jsonify({
            "error": "No readings found for this device",
            "device_id": device_id
        }), 404

    return jsonify({
        "device_id": device_id,
        "total_records": len(readings),
        "sensor_readings": readings
    }), 200


# Home route
@app.route('/')
def home():
    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)

