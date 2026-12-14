
const API_URL = "http://127.0.0.1:5000/api/sensor-data";

// Load sensor readings from Flask API
async function loadReadings() {
    const table = document.getElementById("readingsTable");

    try {
        const response = await fetch(API_URL);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load readings");
        }

        const readings = data.sensor_readings || [];

        // Update total readings
        document.getElementById("totalReadings").textContent =
            readings.length;

        // Calculate average temperature and humidity
        if (readings.length > 0) {
            const avgTemp = readings.reduce(
                (sum, item) => sum + Number(item.temperature), 0
            ) / readings.length;

            const avgHumidity = readings.reduce(
                (sum, item) => sum + Number(item.humidity), 0
            ) / readings.length;

            document.getElementById("avgTemperature").textContent =
                avgTemp.toFixed(1) + " °C";

            document.getElementById("avgHumidity").textContent =
                avgHumidity.toFixed(1) + " %";
        } else {
            document.getElementById("avgTemperature").textContent = "-- °C";
            document.getElementById("avgHumidity").textContent = "-- %";
        }

        // Display readings in table
        table.innerHTML = "";

        if (readings.length === 0) {
            table.innerHTML =
                '<tr><td colspan="5">No sensor readings available.</td></tr>';
            return;
        }

        readings.forEach(item => {
            const row = document.createElement("tr");

            [
                item.id,
                item.device_id,
                Number(item.temperature).toFixed(1) + " °C",
                Number(item.humidity).toFixed(1) + " %",
                item.timestamp
            ].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });

            table.appendChild(row);
        });

    } catch (error) {
        table.innerHTML =
            '<tr><td colspan="5">Could not connect to the API. Check whether Flask is running.</td></tr>';

        console.error("Error loading readings:", error);
    }
}


// Submit new sensor reading
document.getElementById("sensorForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const deviceId = document.getElementById("deviceId").value.trim();
    const temperature = document.getElementById("temperature").value;
    const humidity = document.getElementById("humidity").value;
    const message = document.getElementById("message");

    message.textContent = "Submitting sensor data...";
    message.style.color = "#2563eb";

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                device_id: deviceId,
                temperature: temperature,
                humidity: humidity
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Failed to submit data");
        }

        message.textContent = "✓ Sensor data submitted successfully!";
        message.style.color = "#15803d";

        document.getElementById("sensorForm").reset();

        // Refresh dashboard and readings
        await loadReadings();

    } catch (error) {
        message.textContent = "Error: " + error.message;
        message.style.color = "#dc2626";

        console.error("Submission error:", error);
    }
});


// Load data when website opens
document.addEventListener("DOMContentLoaded", loadReadings);
