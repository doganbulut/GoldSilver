from monitor_core import HeadlessController
import time
import sys

def test_switch():
    print("Initializing Controller in Yahoo mode...")
    # Force start with yahoo
    c = HeadlessController()
    c.set_data_source("yahoo") 
    c.db.save_config("data_source", "yahoo") # Ensure persist
    
    print("Starting Monitoring...")
    c.start_monitoring()
    time.sleep(5)
    
    print(f"Current Prices (Yahoo): {c.state['prices']}")
    
    print("\n--- SWITCHING TO BINANCE ---")
    c.set_data_source("binance")
    
    print("Waiting for uptake (15s)...")
    last_gold = c.state['prices'].get('gold')
    
    for i in range(15):
        time.sleep(1)
        curr_gold = c.state['prices'].get('gold')
        sys.stdout.write(f"\rT+{i+1} Gold: {curr_gold} (Prev: {last_gold})")
        if curr_gold != last_gold and curr_gold is not None:
            print(f"\n[SUCCESS] Price changed! {last_gold} -> {curr_gold}")
            last_gold = curr_gold
            
    print("\n\nFinal State:")
    print(f"Source: {c.monitor.source}")
    print(f"Prices: {c.state['prices']}")
    
    c.stop_monitoring()

if __name__ == "__main__":
    test_switch()
