from flask import Flask, request, jsonify, render_template_string
import json, os, time

app = Flask(__name__, static_folder="static")

DATA_FILE = "data.json"

users = {}

if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)

def blii(sqm):
    B = 10 ** ((21.6 - sqm) / 2.5)
    return 100 * (1 - math.exp(-1.3 * (B ** 0.7)))

def get_gps(user):
    if user in users:
        return users[user]["lat"], users[user]["lon"]
    return None, None

@app.route("/static/<path:path>")
def static_files(path):
    return app.send_static_file(path)

@app.route("/upload", methods=["POST"])
def upload():
    data = request.json

    user = data.get("user", "anon")

    lat, lon = get_gps(user)

    data["user"] = user
    data["lat"] = lat
    data["lon"] = lon

    sqm = data.get("sqm", 0)
    data["blii"] = blii(sqm)

    with open(DATA_FILE, "r") as f:
        all_data = json.load(f)

    all_data.append(data)

    with open(DATA_FILE, "w") as f:
        json.dump(all_data, f)

    return jsonify({"ok": True, "user": user, "blii": data["blii"]})

@app.route("/data")
def data():
    user = request.args.get("user")
    with open(DATA_FILE, "r") as f:
        all_data = json.load(f)
    if user:
        all_data = [d for d in all_data if d.get("user") == user]

    return jsonify(json.load(f))

@app.route("/manifest.json")
def manifest():
    return app.send_static_file("manifest.json")

@app.route("/sw.js")
def sw():
    return app.send_static_file("sw.js")

@app.route("/gps", methods=["POST"])
def gps():
    data = request.json
    user = data.get("user", "anon")

    users[user] = {
        "lat": data["lat"],
        "lon": data["lon"],
        "timestamp": time.time()
    }

    return jsonify({"ok": True})

@app.route("/")
def index():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>SkyMap</title>

<meta name="viewport" content="width=device-width, initial-scale=1.0">

<link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>
<script src="https://unpkg.com/leaflet.heat/dist/leaflet-heat.js"></script>

<style>
body { margin:0; background:black; color:white; font-family:Arial; }
#map { height:100vh; width:100vw; }
#ui {
    position:absolute;
    z-index:1000;
    top:10px;
    left:10px;
    background:rgba(0,0,0,0.8);
    padding:10px;
    border-radius:10px;
}
input, button { width:100%; margin-top:5px; }
</style>
<link rel="manifest" href="/manifest.json?v=2">
<link rel="apple-touch-icon" href="/static/icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
</head>

<body>

<div id="ui">
<h3>SkyMap</h3>
<input type="range" id="slider">
<div id="time"></div>
</div>

<div id="map"></div>

<script>

const map = L.map('map').setView([39.5, -75.5], 7);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

let heat = L.heatLayer([], {radius:25}).addTo(map);
let markers = [];
let allData = [];

function normalize(t){
    if(!t) return 0;
    if(t > 9999999999) return Math.floor(t/1000);
    return t;
}

function render(points){

    markers.forEach(m => map.removeLayer(m));
    markers = [];

    let heatData = [];

    points.forEach(p => {

        if(p.lat && p.lon){

            let ts = normalize(p.timestamp);

            let m = L.marker([p.lat, p.lon])
                .addTo(map)
                .bindPopup(
                    "SQM: " + p.sqm + "<br>" +
                    "Bortle: " + p.bortle + "<br>" +
                    "BLII: " + p.blii.toFixed(2) + "<br>" +
                    "Time: " + new Date(ts*1000).toLocaleString()
                );

            markers.push(m);

            heatData.push([p.lat, p.lon, Math.max(0, 22 - p.sqm)]);
        }
    });

    heat.setLatLngs(heatData);
}

function updateSlider(){

    if(allData.length === 0) return;

    let times = allData.map(p => normalize(p.timestamp));

    let min = Math.min(...times);
    let max = Math.max(...times);

    let s = document.getElementById("slider");

    s.min = min;
    s.max = max;
    s.value = max;

    document.getElementById("time").innerText =
        new Date(max*1000).toLocaleString();

    s.oninput = () => {
        let t = parseFloat(s.value);

        document.getElementById("time").innerText =
            new Date(t*1000).toLocaleString();

        render(allData.filter(p => normalize(p.timestamp) <= t));
    };
}

let selectedUser = null;

function refresh(){
    let url = "/data";
    if(selectedUser){
        url += "?user=" + selectedUser;
    }

    fetch(url)
        .then(r => r.json())
        .then(d => {
            allData = d;
            render(allData);
            updateSlider();
        });
}

refresh();
setInterval(refresh, 5000);

function sendGPS() {

    navigator.geolocation.getCurrentPosition(pos => {

        fetch("/gps", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                user: localStorage.getItem("user") || "anon",
                lat: pos.coords.latitude,
                lon: pos.coords.longitude
            })
        });

    });

}

setInterval(sendGPS, 5000);

if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js");
}

</script>

</body>
</html>
""")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)