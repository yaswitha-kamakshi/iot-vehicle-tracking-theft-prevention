# 🚗 IoT Vehicle Tracking & Theft Prevention System

A software-simulated implementation of an IoT vehicle tracker. A Python "virtual vehicle" stands in for the ESP32, GPS module and relay, and sends live data over MQTT to a Node-RED dashboard with a map, geofence alerts, remote engine lock and Telegram notifications.

---

## ✨ Features

- 📍 **Live GPS tracking** on an interactive map
- 🗺️ **Route history** drawn as a trail behind the vehicle
- 🛑 **Geofence alert** when the vehicle leaves a 200 m safe zone
- 🔒 **Remote engine lock/unlock** from the dashboard
- 🚨 **Theft detection** when the vehicle moves while locked
- 📲 **Telegram notifications** for every alert
- 📊 **Trip analytics**: distance, average speed, idle time, max speed
- 📈 **Live speed chart** and a CSV trip log

---

## 🏗️ Architecture

```
🐍 Python simulator (virtual ESP32 + GPS + relay)
            │  MQTT
            ▼
     🦟 Mosquitto broker
            │
            ▼
      🔴 Node-RED
   ┌────────┼─────────────┬───────────────┐
   ▼        ▼             ▼               ▼
 🗺️ Map   📟 Dashboard   📲 Telegram   📊 Trip analytics
```

### 🔁 Hardware → software mapping

| Original hardware | Software replacement |
|---|---|
| ESP32 + NEO-6M GPS | `vehicle_simulator.py` generating GPS points |
| Relay (engine cut-off) | A `locked` flag controlled by MQTT commands |
| Buzzer | A `buzzer` field and theft-alert status |
| Cloud dashboard | Node-RED dashboard and worldmap |

### 📡 MQTT topics

| Topic | Direction | Content |
|---|---|---|
| `veh/node1/data` | Simulator → Node-RED | `lat, lon, speed, sats, relay, buzzer` |
| `veh/node1/status` | Simulator → Node-RED | Engine and alert messages |
| `veh/node1/control` | Node-RED → Simulator | `LOCK` or `UNLOCK` |

---

## 🧰 Tech stack

| Tool | Purpose |
|---|---|
| 🐍 Python 3 + `paho-mqtt` | Virtual vehicle |
| 🦟 Eclipse Mosquitto | MQTT broker |
| 🔴 Node-RED | Flows, logic, dashboard |
| 🗺️ node-red-contrib-web-worldmap | Live map |
| 📟 node-red-dashboard | Gauge, buttons, charts |
| 📲 node-red-contrib-telegrambot | Telegram alerts |

---

## 📁 Project files

```
iot-project/
├── vehicle_simulator.py        # virtual vehicle
├── vehicle_tracker_flow.json   # dashboard, map, geofence, controls
├── trip_history_flow.json      # trip analytics and CSV log
├── screenshots/                # results
└── README.md
```

---

## 🚀 Setup

1. 🐍 Install Python 3.9+ and run:
   ```
   pip install "paho-mqtt>=2.0"
   ```
2. 🦟 Install and start **Mosquitto** (listens on `localhost:1883`).
3. 🔴 Install Node.js, then run:
   ```
   npm install -g node-red
   node-red
   ```
4. 🧩 In Node-RED open **Menu → Manage palette → Install** and add:
   - `node-red-dashboard`
   - `node-red-contrib-web-worldmap`
   - `node-red-contrib-telegrambot`
5. 📥 Import `vehicle_tracker_flow.json` and `trip_history_flow.json` (**Menu → Import**) and click **Deploy**.
6. 📲 *(Optional)* Create a Telegram bot with **@BotFather**, then add your own bot token in the telegram sender node and your own chat ID in the *Format Telegram* function node.

> 🔐 **Never commit your bot token.** Keep it only in Node-RED's credential store.

---

## ▶️ Run the demo

**🟢 Normal drive**
```
python vehicle_simulator.py --scenario normal
```
The car sits parked for 10 seconds, then drives at about 30 km/h.

**🔴 Theft scenario**
```
python vehicle_simulator.py --scenario theft
```
The vehicle starts locked and is moved after 15 seconds, which triggers the theft alert.

**⏩ Faster trips:** add `--speedup 5`.

| 🌐 Page | Address |
|---|---|
| Dashboard | `http://localhost:1880/ui` |
| Map | `http://localhost:1880/worldmap` |
| Node-RED editor | `http://localhost:1880` |

---

## 🧪 Test results

| Test | Result |
|---|---|
| 📍 Live tracking on map | ✅ Pass |
| 🚦 Speed gauge (about 30 km/h) | ✅ Pass |
| 🔒 Remote lock while parked | ✅ Pass |
| ⚠️ Lock refused while moving (safety rule) | ✅ Pass |
| 🛑 Geofence alert past 200 m | ✅ Pass |
| 🚨 Theft alert while locked | ✅ Pass |
| 📲 Telegram notification | ✅ Pass |
| 📊 Trip analytics and speed chart | ✅ Pass |

---

## 📸 Screenshots

### 🔴 Node-RED flows
![Vehicle Tracker flow](images/flow_vehicle_tracker.png)
![Trip History flow](images/flow_trip_history.png)

### 🗺️ Live map and route
![Start position](images/start_map.png)
![Map with route](images/map.png)

### 📟 Dashboard
![Dashboard](images/dashboard.png)

### 📲 Telegram alert
![Telegram alert](images/telegram_alert.png)

### 📊 Trip history
![Trip history](images/trip_history.png)

---

## ⚠️ Limitations

- 🧪 GPS data is simulated, not read from a real receiver.
- 🌐 MQTT runs on `localhost` without TLS or authentication.
- 📶 No GSM/SMS fallback when the internet is unavailable.
- 💾 Trip history is stored in Node-RED memory and a CSV file, not a database.

## 🔮 Future work

- 🔧 Run the same design on a real **ESP32 + NEO-6M GPS + relay**
- 🔒 Secure MQTT with usernames, passwords and TLS
- 📡 Add a **SIM800L** GSM module for SMS alerts and tracking without Wi-Fi
- 🗄️ Store history in **InfluxDB** and visualise it in **Grafana**
- 📱 Build a mobile app for control and alerts

---

## 👩‍💻 Author

**Yaswitha Kamakshi**

- 🐙 GitHub: [@yaswitha-kamakshi](https://github.com/yaswitha-kamakshi/iot-vehicle-tracking-theft-prevention)
- 💼 LinkedIn: [Yaswitha Kamakshi](https://www.linkedin.com/in/yaswitha-kamakshi-292b5242b)
- 📧 Email: yaswithakamakshi.5pq@gmail.com

---

## 📄 License

This project is for educational purposes. 🎓

⭐ If you found this project useful, please star the repository!
