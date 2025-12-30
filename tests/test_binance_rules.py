from monitor_core import HeadlessController
import pandas as pd
import datetime
import pytz

def test_binance_stop_loss():
    print("Initializing Controller (Headless)...")
    c = HeadlessController()
    
    # 1. Simulate Binance Data Source
    c.set_data_source("binance")
    
    # 2. Add a test rule: Gold, 5 mins, 0.1% drop
    # We will clear existing rules first to avoid noise, or just add one and check for it
    print("Adding test rule: Gold, 10 min window, 1.0% drop")
    c.db.time_rules_db_path = "test_settings.db" # Avoid messing with real DB? 
    # Actually HeadlessController inits DB. 
    # Let's just insert a rule directly or update.
    # Safe way: Delete all rules, add one.
    # But that deletes user data.
    # PROPER WAY: Mock get_time_rules? 
    # Let's manually inject the rule into the loop logic helper or just trust the DB works and add a rule.
    # Let's add a temporary rule and then delete it.
    
    c.db.add_time_rule("gold", 10, 1.0)
    uploaded_rules = c.db.get_time_rules()
    rule_id = uploaded_rules[-1][0] # ID of inserted rule
    print(f"Rule inserted with ID: {rule_id}")
    
    try:
        # 3. Create Fake History (Binance Format)
        # 10 minutes ago price was 2000. Now it is 1950 (2.5% drop) -> Should trigger
        now = pd.Timestamp.now(tz='UTC')
        timestamps = [now - pd.Timedelta(minutes=i) for i in range(15)]
        timestamps.reverse() # Oldest first
        
        # Prices: 2000 for most, then drop to 1950 at the end
        prices = [2000.0] * 14 + [1950.0]
        
        df = pd.DataFrame({'Close': prices}, index=timestamps)
        # Verify index tz
        # Index created with tz='UTC' so it is aware.
        
        print("Fake History Head:")
        print(df.head())
        print("Fake History Tail:")
        print(df.tail())
        
        history = {"gold": df}
        current_prices = {"gold": 1950.0}
        
        # 4. Run Check
        print("Running check_time_rules...")
        # We need to capture the alarm trigger.
        # Trigger alarm updates self.state["alerts"]
        
        c.check_time_rules(current_prices, history)
        
        # 5. Assert
        alerts = c.state["alerts"]
        print("Alerts:", alerts)
        
        if "gold" in alerts and alerts["gold"]["type"] == "low":
            print("SUCCESS: Low alarm triggered for Gold!")
            print(f"Msg: {alerts['gold']['msg']}")
        else:
            print("FAILURE: No alarm triggered.")
            exit(1)
            
    finally:
        # Cleanup rule
        print(f"Cleaning up rule {rule_id}...")
        c.db.delete_time_rule(rule_id)

if __name__ == "__main__":
    test_binance_stop_loss()
