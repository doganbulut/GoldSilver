from flask import Flask, render_template, jsonify, request
from core.monitor_core import HeadlessController
import threading

app = Flask(__name__)

# Single instance of controller
controller = HeadlessController()

@app.route('/')
def home():
    return render_template('dashboard.html')

@app.route('/settings')
def settings_page():
    return render_template('settings.html')

@app.route('/api/data')
def get_data():
    return jsonify(controller.get_web_data())

@app.route('/api/history/<metal>')
def get_history(metal):
    return jsonify(controller.get_metal_history(metal))

@app.route('/api/control', methods=['POST'])
def control():
    # action: start, stop
    data = request.json
    action = data.get("action")
    
    if action == "start":
        controller.start_monitoring()
    elif action == "stop":
        controller.stop_monitoring()
    
    return jsonify({"status": "ok", "monitoring": controller.state["monitoring"]})

@app.route('/api/mute', methods=['POST'])
def mute():
    # Toggle mute for metal
    data = request.json
    metal = data.get("metal")
    if metal:
        if metal in controller.state["muted"]:
            del controller.state["muted"][metal]
        else:
            controller.state["muted"][metal] = time.time()
    return jsonify({"status": "ok", "muted": list(controller.state["muted"].keys())})

@app.route('/api/stoploss', methods=['GET', 'POST', 'PUT', 'DELETE'])
def stoploss_rules():
    if request.method == 'GET':
        # List all rules
        rules = controller.db.get_time_rules()
        # id, metal, duration, percent
        return jsonify([{"id": r[0], "metal": r[1], "duration": r[2], "percent": r[3]} for r in rules])
    
    elif request.method == 'POST':
        # Add rule
        data = request.json
        metal = data.get("metal")
        duration = int(data.get("duration", 0))
        percent = float(data.get("percent", 0.0))
        
        if metal and duration > 0 and percent > 0:
            controller.db.add_time_rule(metal, duration, percent)
            return jsonify({"status": "ok"})
        return jsonify({"status": "error", "msg": "Invalid data"}), 400
    
    elif request.method == 'PUT':
        # Update rule
        data = request.json
        rule_id = data.get("id")
        metal = data.get("metal")
        duration = int(data.get("duration", 0))
        percent = float(data.get("percent", 0.0))
        
        if rule_id and metal and duration > 0 and percent > 0:
            controller.db.update_time_rule(rule_id, metal, duration, percent)
            return jsonify({"status": "ok"})
        return jsonify({"status": "error", "msg": "Invalid data"}), 400

    elif request.method == 'DELETE':
        # Delete rule
        rule_id = request.json.get("id")
        if rule_id:
            controller.db.delete_time_rule(rule_id)
            return jsonify({"status": "ok"})
        return jsonify({"status": "error"}), 400


@app.route('/api/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'GET':
        # Return current settings for all metals + config
        db_settings = controller.db.load_settings()
        config = {
            "telegram_token": controller.db.get_config("telegram_token") or "",
            "telegram_chat_id": controller.db.get_config("telegram_chat_id") or "",
            "tts_enabled": controller.tts_enabled,
            "sound_enabled": controller.sound_enabled,
            "telegram_enabled": controller.telegram_enabled,
            "data_source": controller.data_source
        }
        return jsonify({"limits": db_settings, "config": config})
    
    elif request.method == 'POST':
        data = request.json
        # Save Limits
        limits = data.get("limits", {})
        for metal, vals in limits.items():
            controller.db.save_setting(metal, vals.get("high"), vals.get("low"), vals.get("pct"))
            
        # Save Config
        config = data.get("config", {})
        controller.db.save_config("telegram_token", config.get("telegram_token", ""))
        controller.db.save_config("telegram_chat_id", config.get("telegram_chat_id", ""))
        controller.db.save_config("tts_enabled", "1" if config.get("tts_enabled") else "0")
        controller.db.save_config("sound_enabled", "1" if config.get("sound_enabled") else "0")
        controller.db.save_config("sound_enabled", "1" if config.get("sound_enabled") else "0")
        controller.db.save_config("telegram_enabled", "1" if config.get("telegram_enabled") else "0")
        
        # Save Data Source
        ds = config.get("data_source")
        if ds:
            controller.set_data_source(ds)
        
        # Reload config in controller
        controller.reload_config()
        # Restart bot if token changed?
        # For simplicity, we can restart bot here or just let reload handle it (if reload handles bot restart)
        # Controller's reload_config doesn't restart bot. Let's explicit restart.
        controller.start_telegram_bot()

        return jsonify({"status": "saved"})

import time # Needed for mute toggle

if __name__ == '__main__':
    # Auto-start monitoring on launch?
    controller.start_monitoring()
    
    # Run server
    # host='0.0.0.0' allows external access (required for Pi remote access)
    app.run(host='0.0.0.0', port=5000, debug=False)
