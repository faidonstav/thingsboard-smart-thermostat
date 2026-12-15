# Smart Thermostat on ThingsBoard

A smart-home thermostat built on the [ThingsBoard](https://thingsboard.io/) IoT platform. It has a custom dashboard widget, a rule chain with five operating modes, live outdoor weather from OpenWeatherMap, and a Python simulation of a room's thermal behaviour with a hysteresis-controlled HVAC.

> **Diploma thesis project** — Integrated Master's in Electrical and Computer Engineering, Democritus University of Thrace (specialization: Electronics), 2025.
> Thesis title: *<add your thesis title here>* · Supervisor: *<add supervisor name>*

<!-- Add a screenshot or GIF of the dashboard here. This is the most important part of the README. -->
![Dashboard](docs/dashboard.png)

---

## Features

  - Monitoring the current indoor temperature.
  - Instantly adjusting the target temperature using an interactive slider.
  - Selecting the thermostat operating mode.
  - Switching between heating (Heater) and cooling (Cooler).
  - Enabling and configuring a weekly temperature schedule.
  - Displaying the system's current operating status.
  - Displaying external weather data from OpenWeatherMap.
  - Automating the control logic through ThingsBoard Rule Chains.
  - Simulating the response of an HVAC system in a virtual room.
  - Exchanging data between the ThingsBoard platform and the Python application via MQTT.

## Custom Widgets
The dashboard consists of individual widgets that bring together the thermostat's main functions in a unified interface.

| Widget | Description |
|---|---|
| **Current Temp and Slider** | Displays the current temperature and allows the user to adjust the target temperature. |
| **Time Widget** | Displays the current time. |
| **Thermostat Modes** | Allows the user to select the thermostat's operating mode. |
| **Heater/Cooler Switch** | Selects heating or cooling mode. |
| **Scheduler** | Configures a weekly temperature schedule. |
| **Status Widget** | Displays the current operating status. |
| **Weather Outside** | Displays external weather information. |
| **HVAC Results** | Displays the results of the HVAC simulation. |

- **Five operating modes**, each with separate heating and cooling presets:

  | Mode | Heater | Cooler | 
  |------|--------|--------|
  | Comfort | 23 °C | 24 °C | 
  | Eco | 18 °C | 27 °C | 
  | Vacation | 16 °C | 29 °C | 
  | Sleep | 20 °C | 26 °C | 
  | Scheduler | user-defined | user-defined | 
  | Normal    | user-defined | user-defined |


---

## Architecture and Data Flow

```
                    +----------------------+
                    |   ThingsBoard        |
                    |   Dashboard          |
                    |   Custom Widgets     |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    |   Rule Engine         |
                    |   Rule Chains         |
                    +----------+-----------+
                               |
                   +-----------+-----------+
                   |                       |
                   v                       v
        +--------------------+   +----------------------+
        | Thermo Device      |   | Weather Device       |
        | Attributes/        |   | Weather Telemetry    |
        | Telemetry          |   +----------^-----------+
        +---------+----------+              |
                  |                         | MQTT
                  | MQTT                    |
                  v                         |
        +--------------------+    +----------------------+
        | Python HVAC        |    | Node-RED             |
        | Simulation         |    +----------^-----------+
        +--------------------+               |
                                             | HTTP API
                                  +----------------------+
                                  | OpenWeatherMap       |
                                  +----------------------+
```

### Data Flow
The overall implementation consists of the following components:

1. **ThingsBoard Community Edition**: the central IoT platform for managing devices, attributes, telemetry, dashboards, and automations.
2. **Custom Widgets**: the graphical interface through which the user monitors and controls the thermostat.
3. **Rule Engine / Rule Chains**: processes messages, retrieves and updates attributes, manages system states, and forwards data between devices.
4. **Node-RED and OpenWeatherMap**: retrieves external weather data and forwards it to ThingsBoard via MQTT.
5. **Python HVAC Simulation**: simulates the thermal behavior of a virtual room and exchanges data with ThingsBoard via MQTT.

## Technologies

| Technology | Purpose |
|---|---|
| **ThingsBoard Community Edition** | IoT platform, devices, dashboards, telemetry, and Rule Engine |
| **Docker / Docker Compose** | Running ThingsBoard in containers |
| **HTML / CSS / JavaScript** | Development and styling of custom widgets |
| **MQTT** | Communication between ThingsBoard, Node-RED, and Python |
| **Node-RED** | Retrieving and forwarding external data |
| **OpenWeatherMap API** | Providing real-time weather data |
| **Python** | HVAC system simulation |
| **Paho MQTT** | MQTT client used by the Python application |

## Thermal model

The room is modelled as a single thermal capacitance with a thermal resistance to the outside:

```
dT/dt = [ (T_out − T_in) / R + P_hvac ] / C
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `C` | 10 000 J/K | Thermal capacitance |
| `R` | 0.03 K/W | Thermal resistance |
| `P_hvac` | ±4000 W | HVAC power (heating / cooling) |
| Deadband | ±0.3 °C | Hysteresis around the setpoint |
| Time step | 1 s, 300 steps | One simulation run |

The controller is an on/off thermostat with hysteresis. In heater mode, it turns on at `setpoint − deadband` and off at `setpoint + deadband`. Cooler mode is the mirror image. Energy use is the integral of HVAC power over the run, reported in Wh.

---

## Repository structure

```
.
├── simulation/
│   ├── hvac_simulation.py
│   └── requirements.txt
├── thingsboard/
│   ├── rule_chains/thermostat_rule_chain.json
│   ├── widgets/custom_widget.json
│   └── dashboards/thermostat_dashboard.json
├── node-red/
│   └── weather_flow.json
├── docs/                      # screenshots, diagrams
├── .env.example
└── README.md
```

---

## Prerequisites
The following tools and services are required before running the project:
- Docker Desktop and Docker Compose.
- ThingsBoard (Community Edition) running locally.
- Python 3.9+.
- Node.js and Node-RED.
- A free [OpenWeatherMap](https://openweathermap.org/api) API key
- MQTT communication between the individual services.
> The exact versions depend on the versions of the tools used during implementation. Version constraints are not specified here.
---

## Installation and Execution

### 1. Start ThingsBoard with Docker

Create a directory for the Docker Compose configuration and place the `docker-compose.yml` file inside it, following the ThingsBoard Community Edition installation instructions.

```bash
mkdir tb-docker
cd tb-docker
```

Start the services:

```bash
docker compose up -d
```

Check the status of the containers:

```bash
docker compose ps
```

Access the ThingsBoard interface using the address and port defined in the Compose configuration.

Official documentation:  
[ThingsBoard – Installing ThingsBoard using Docker](https://thingsboard.io/docs/user-guide/install/docker-windows/)

### 2. Configure ThingsBoard

From the ThingsBoard interface:

1. Create the IoT devices required by the application, such as `Thermo Device` and `Weather`.
2. Configure the appropriate device attributes and telemetry keys.
3. Create or import the application's Rule Chains.
4. Create the dashboard and add the custom widgets.
5. Configure each widget's data sources to use the correct device and corresponding keys.

For the application to work correctly, the device names, attributes, and telemetry keys must match those used by the widgets, Rule Chains, and Python script.

### 3. Configure Node-RED and OpenWeatherMap

Install and start Node-RED according to its official documentation.

Then:

1. Create an API key on OpenWeatherMap.
2. Configure a flow that sends an HTTP request to the OpenWeatherMap API.
3. Process the JSON response to extract the required weather data.
4. Forward the data via MQTT to the ThingsBoard `Weather` device.
5. Verify that the data appears in the device's telemetry.

Official documentation:
- [Node-RED – Running locally](https://nodered.org/docs/getting-started/local)
- [OpenWeatherMap – Current Weather Data](https://openweathermap.org/current)

### 4. Configure and Run the Python HVAC Simulation

Create and activate a virtual environment (if the project includes the corresponding Python script):

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

Activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

Install the MQTT client library:

```bash
pip install paho-mqtt
```

Before running the script, configure the ThingsBoard connection details and the appropriate device access token in the script or through environment variables. The script uses the thermostat settings and the external temperature to run the simulation, then publishes the results as telemetry.

> These steps describe the basic environment setup. The exact file names, parameters, and execution command should be adapted to the files included in the repository.

Environment variables:

| Variable | Description |
|----------|-------------|
| `TB_HOST` | ThingsBoard host (default `localhost`) |
| `TB_ACCESS_TOKEN` | Access token of Thermo Device |
| `TB_MQTT_CLIENT_ID` | MQTT client ID (if using client-ID authentication) |

---

## Usage

1. Open the dashboard in ThingsBoard.
2. Choose **Heater** or **Cooler** with the toggle.
3. Set a target temperature with the slider, or activate a mode (Eco, Sleep, Vacation, Comfort).
4. To use the scheduler, enter times and temperatures in the Workdays / Weekend panels, press **Save** on each slot, then enable **Scheduler**.
5. Watch the simulated room temperature and energy consumption update after each simulation run.

---


---

## Known limitations

- The Scheduler script converts times with a hardcoded `−3` hour offset to match the local time zone. It does not adapt to daylight saving time.
- Sleep mode's 7-hour timer is stored in message metadata, which doesn't persist between rule-chain runs. The timer therefore doesn't work as intended.
- Mode precedence is implicit: a mode preset only applies when all other modes are off.
- The simulation runs in fixed 300-second batches and shows a Matplotlib window after each run.
- Weather location (Thessaloniki) is hardcoded in the Node-RED flow.

---

## Future work

- Per-slot scheduler time zones and day-of-week selection
- Persistent sleep timer using server attributes
- Multiple rooms / zones
- A more detailed thermal model (multiple nodes, solar gains)

---

## Reference

This project is based on the diploma thesis:

**Faidon Stavridis**,  
*User interfaces for smart buildings*,  
Department of Electrical and Computer Engineering,  
Democritus University of Thrace, August 2025.
## License

Released under the MIT License. See [LICENSE](LICENSE).