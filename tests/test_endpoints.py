import requests
import sys

BASE_URL = "http://127.0.0.1:5000"

def test_homepage():
    print(f"Testing Homepage ({BASE_URL}/)...")
    try:
        r = requests.get(BASE_URL)
        if r.status_code == 200:
            print("[OK] Homepage OK")
        else:
            print(f"[FAIL] Homepage Failed: {r.status_code}")
    except Exception as e:
        print(f"[ERR] Connection Error: {e}")

def test_api_data():
    print(f"\nTesting API Data ({BASE_URL}/api/data)...")
    try:
        r = requests.get(f"{BASE_URL}/api/data")
        if r.status_code == 200:
            data = r.json()
            required_keys = ["prices", "alerts", "monitoring", "settings", "stop_loss_rules"]
            missing = [k for k in required_keys if k not in data]
            
            if not missing:
                print("[OK] API Structure OK")
                print(f"   Prices: {data.get('prices')}")
                print(f"   Rules: {data.get('stop_loss_rules')}")
            else:
                print(f"[FAIL] Missing Keys: {missing}")
        else:
            print(f"[FAIL] API Data Failed: {r.status_code}")
    except Exception as e:
        print(f"[ERR] Connection Error: {e}")

def test_api_history(metal):
    print(f"\nTesting History API ({BASE_URL}/api/history/{metal})...")
    try:
        r = requests.get(f"{BASE_URL}/api/history/{metal}")
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, list):
                print(f"[OK] History Data OK (Count: {len(data)} items)")
                if len(data) > 0:
                    print(f"   Sample: {data[0]}")
            else:
                print("[FAIL] Invalid Data Format (Expected List)")
        else:
            print(f"[FAIL] History API Failed: {r.status_code}")
    except Exception as e:
        print(f"[ERR] Connection Error: {e}")

def test_api_settings():
    print(f"\nTesting API Settings ({BASE_URL}/api/settings)...")
    try:
        r = requests.get(f"{BASE_URL}/api/settings")
        if r.status_code == 200:
            data = r.json()
            config = data.get("config", {})
            source = config.get("data_source", "UNKNOWN")
            print(f"[OK] Data Source: {source}")
        else:
            print(f"[FAIL] Settings API Failed: {r.status_code}")
    except Exception as e:
        print(f"[ERR] Connection Error: {e}")

def monitor_prices(seconds=15):
    print(f"\nMonitoring Prices for {seconds} seconds...")
    import time
    start = time.time()
    last_gold = None
    
    while time.time() - start < seconds:
        try:
            r = requests.get(f"{BASE_URL}/api/data")
            if r.status_code == 200:
                price = r.json().get("prices", {}).get("gold")
                if price != last_gold:
                    print(f"[{time.strftime('%H:%M:%S')}] Gold Price: {price}")
                    last_gold = price
                else:
                    sys.stdout.write(".")
                    sys.stdout.flush()
            time.sleep(2)
        except:
             pass
    print("\nDone.")

if __name__ == "__main__":
    test_api_settings()
    monitor_prices()
