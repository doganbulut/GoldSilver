from monitor_core import HeadlessController
import time

def debug():
    print("Initializing Controller...")
    c = HeadlessController()
    print(f"Initial Data Source: {c.data_source}")
    print(f"Monitor Source target: {c.monitor.source}")

    print("\n--- Testing Binance Switch ---")
    c.set_data_source("binance")
    print(f"New Data Source: {c.data_source}")
    print(f"Monitor Source target: {c.monitor.source}")
    
    print("\n--- Starting Monitor (10s) ---")
    c.start_monitoring()
    time.sleep(10)
    
    print("\n--- Checking Prices ---")
    print(f"Prices: {c.state['prices']}")
    
    c.stop_monitoring()
    print("Done.")

if __name__ == "__main__":
    debug()
