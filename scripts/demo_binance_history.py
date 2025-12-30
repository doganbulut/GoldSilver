import requests
import pandas as pd
from datetime import datetime

def fetch_binance_history(symbol="PAXGUSDT", interval="1d", limit=30):
    print(f"Fetching {limit} {interval} candles for {symbol} from Binance...")
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        
        if not isinstance(data, list):
            print("Error: Invalid response")
            return

        # Binance response: 
        # [
        #   [
        #     1499040000000,      // Open time
        #     "0.01634790",       // Open
        #     "0.80000000",       // High
        #     "0.01575800",       // Low
        #     "0.01577100",       // Close
        #     ...
        #   ]
        # ]
        
        print(f"fetched {len(data)} records.")
        print("-" * 40)
        print(f"{'Date':<12} | {'Close Price':<15}")
        print("-" * 40)
        
        for candle in data:
            ts = candle[0]
            close_price = float(candle[4])
            date_str = datetime.fromtimestamp(ts / 1000).strftime('%Y-%m-%d')
            print(f"{date_str:<12} | ${close_price:.2f}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    fetch_binance_history()
