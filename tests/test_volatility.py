import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.monitor_core import HeadlessController
import pandas as pd
import time

def test_volatility_alerts():
    print("Initializing Controller (Headless)...")
    c = HeadlessController()
    
    # Use 'binance' source logic for simulation
    c.set_data_source("binance")
    
    # Clean up previous test rules if possible, or just add new ones
    # We will add a 10 min, 1.0% change rule
    print("Adding test rule: Gold, 10 min window, 1.0% change")
    
    # We can invoke add_time_rule via DB directly
    c.db.add_time_rule("gold", 10, 1.0)
    
    # Get the ID to delete later
    rules = c.db.get_time_rules()
    rule_id = rules[-1][0]
    print(f"Rule inserted with ID: {rule_id}")

    try:
        # TEST 1: Sudden DROP
        print("\n--- TEST 1: Sudden DROP ---")
        now = pd.Timestamp.now(tz='UTC')
        timestamps = [now - pd.Timedelta(minutes=i) for i in range(15)]
        timestamps.reverse()
        
        # Prices: 2000 -> 1950 (2.5% Drop)
        prices_drop = [2000.0] * 14 + [1950.0]
        df_drop = pd.DataFrame({'Close': prices_drop}, index=timestamps)
        
        history_drop = {"gold": [{"t": t.timestamp()*1000, "y": p} for t, p in zip(timestamps, prices_drop)]}
        current_drop = {"gold": 1950.0}
        
        c.state["alerts"] = {} # Reset alerts
        c.check_time_rules(current_drop, history_drop)
        
        if "gold" in c.state["alerts"] and c.state["alerts"]["gold"]["type"] == "low":
            print("SUCCESS: Drop detected!")
            print(f"Msg: {c.state['alerts']['gold']['msg']}")
        else:
            print("FAILURE: Drop NOT detected.")
            print("Alerts:", c.state["alerts"])

        # TEST 2: Sudden RISE
        print("\n--- TEST 2: Sudden RISE ---")
        # Prices: 2000 -> 2050 (2.5% Rise)
        prices_rise = [2000.0] * 14 + [2050.0]
        
        history_rise = {"gold": [{"t": t.timestamp()*1000, "y": p} for t, p in zip(timestamps, prices_rise)]}
        current_rise = {"gold": 2050.0}
        
        c.state["alerts"] = {} # Reset alerts
        c.check_time_rules(current_rise, history_rise)
        
        if "gold" in c.state["alerts"] and c.state["alerts"]["gold"]["type"] == "high":
            print("SUCCESS: Rise detected!")
            print(f"Msg: {c.state['alerts']['gold']['msg']}")
        else:
            print("FAILURE: Rise NOT detected.")
            print("Alerts:", c.state["alerts"])
            
    finally:
        print(f"Cleaning up rule {rule_id}...")
        c.db.delete_time_rule(rule_id)

if __name__ == "__main__":
    test_volatility_alerts()
