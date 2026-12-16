import paho.mqtt.client as mqtt
import numpy as np
import matplotlib.pyplot as plt
import json
import time
import os
from dotenv import load_dotenv

load_dotenv() # reads .env into environment variables



# ThingsBoard MQTT Broker
THINGSBOARD_HOST = os.getenv("TB_HOST", "localhost")
ACCESS_TOKEN = os.getenv("TB_ACCESS_TOKEN")
CLIENT_ID = os.getenv("TB_MQTT_CLIENT_ID")

ATTRIBUTE_NAMES = ["temperature", "outdoor_temp", "state"] 

last_value = None
T_setpoint = None 
mode = "heater" # default state
request_id = 0

# Simulation parameters
time_steps = 100  # Number of time steps
dt = 1  # Time step duration (seconds)

# Model parameters
C = 1e4  # Thermal capacitance (J/K)
R = 0.03  # Thermal resistance (K/W)
T_out = 5  # Outdoor temperature (°C)
initial_temperature = 29  # Initial indoor temperature (°C)

# HVAC parameters
# T_setpoint = 10  # Setpoint temperature (°C)
max_heating_power = 4000    # Maximum HVAC power output (W
max_cooling_power = -4000  # Maximum HVAC power output (W)
deadband = 0.3  # Deadband for temperature fluctuations (± °C)


# ----------------------------------------------------
# Callback on connect
def request_attributes():
    global request_id
    request_id += 1
    request_payload = {"sharedKeys": ",".join(ATTRIBUTE_NAMES)}
    client.publish(f"v1/devices/me/attributes/request/{request_id}", json.dumps(request_payload), 1)

def on_connect(client, userdata, flags, rc):
    print("Συνδέθηκε με κωδικό:", rc) 
    
    client.subscribe("v1/devices/me/attributes/response/+") 
    client.subscribe("v1/devices/me/attributes")
    request_attributes()

   

# Callback on message
def on_message(client, userdata, msg):

    global last_value, T_setpoint, T_out, mode
    try:
        data = json.loads(msg.payload.decode())

        if "shared" in data:
            if "temperature" in data["shared"]:
                value = data["shared"]["temperature"]
                if value != last_value:
                    print(f"New setpoint: {value} °C")
                    last_value = value
                    T_setpoint = value

            if "outdoor_temp" in data["shared"]:
                outdoor_value = data["shared"]["outdoor_temp"]
                if outdoor_value != T_out:
                    T_out = outdoor_value
                    print(f"Outdoor Temperature: {T_out} °C")

            if "state" in data["shared"]:
                state_value = data["shared"]["state"]
                if state_value != mode:
                    mode = state_value
                    print(f"Mode changed to: {mode}")

    except Exception as e:
        print("Σφάλμα στο parsing:", e)
  

# ----------------------------------------------------
client = mqtt.Client(client_id=CLIENT_ID)
#client.username_pw_set(ACCESS_TOKEN)
client.on_connect = on_connect
client.on_message = on_message

client.connect(THINGSBOARD_HOST, 1883, 60)


client.loop_start()
# client.loop_forever()

while True: 
    while T_setpoint is None:
        print("Περιμένουμε το setpoint από ThingsBoard...")
        request_attributes()
        time.sleep(1)

    print(f"Ξεκινάμε simulation με setpoint: {T_setpoint} °C")

# ----------------- Initialize simulation arrays --------
 
    T_in = np.zeros(time_steps)
    T_in[0] = initial_temperature
    P_hvac_array = np.zeros(time_steps)
    setpoint_history = np.full(time_steps, T_setpoint, dtype=float)
    energy_consumption_Wh = 0.0
    hvac_on = False

    # ----------------- Simulation loop ---------------------
    for t in range(1, time_steps):
        request_attributes()
        setpoint_history[t] = T_setpoint
        sp = T_setpoint   

        # Hysteresis control
        if mode == "heater":
            if hvac_on:
                if T_in[t - 1] >= T_setpoint + deadband:
                    hvac_on = False
            else:
                if T_in[t - 1] <= T_setpoint - deadband:
                    hvac_on = True

        if mode == "cooler":
            if hvac_on:
                if T_in[t - 1] <= T_setpoint - deadband:
                    hvac_on = False
            else:
                if T_in[t - 1] >= T_setpoint + deadband:
                    hvac_on = True

        # HVAC power
        if mode == "heater":
            P_hvac = max_heating_power if hvac_on else 0
        elif mode == "cooler":
            P_hvac = max_cooling_power if hvac_on else 0
        else:
            P_hvac = 0

        P_hvac_array[t] = abs(P_hvac)

        # Temperature update
        dT = (T_out - T_in[t - 1]) / R + P_hvac
        
        T_in[t] = T_in[t - 1] + (dT / C) * dt
        
        time.sleep(dt)  

    energy_consumption_Wh = np.sum(P_hvac_array) * dt / 3600  # Wh

    print("\n--- Simulation ---")
    print(f"Final Temperature: {T_in[-1]:.2f} °C")
    print(f"Total Energy Consumption: {energy_consumption_Wh:.2f} Wh")

    telemetry = {
        "final_temperature": round(T_in[-1], 2),
        "energy_consumption_Wh": round(energy_consumption_Wh, 2)
    }
    client.publish("v1/devices/me/telemetry", json.dumps(telemetry), 1)
    print("Απεστάλησαν στο ThingsBoard:", telemetry)

    # Plotting the results
    plt.figure(figsize=(10, 5))
    plt.plot(np.arange(time_steps) * dt, T_in, label='Indoor Temperature')
    plt.axhline(T_setpoint + deadband, color='orange', linestyle='--', label='Upper Deadband')
    plt.axhline(T_setpoint - deadband, color='green', linestyle='--', label='Lower Deadband')
    plt.xlabel('Time (s)')
    plt.ylabel('Temperature (°C)')
    plt.title('Temperature Evolution from ThingsBoard')
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.show()

