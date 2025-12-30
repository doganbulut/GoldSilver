import requests
import pandas as pd
import numpy as np

def calculate_rsi(data, window=14):
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def calculate_sma(data, window=14):
    return data.rolling(window=window).mean()

def demo_indicators():
    symbol = "PAXGUSDT"
    print(f"Fetching data for {symbol} to calculate indicators...")
    
    # Fetch 100 candles to have enough data for RSI
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=1h&limit=100"
    r = requests.get(url, timeout=10)
    raw_data = r.json()
    
    df = pd.DataFrame(raw_data, columns=['timestamp', 'O', 'H', 'L', 'Close', 'V', 'CT', 'QV', 'N', 'TB', 'TQ', 'I'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df.set_index('timestamp', inplace=True)
    df['Close'] = df['Close'].astype(float)
    
    print(f"Data fetched: {len(df)} records.")
    
    # Calculate Indicators
    print("Calculating SMA-14 and RSI-14...")
    df['SMA_14'] = calculate_sma(df['Close'], 14)
    df['RSI_14'] = calculate_rsi(df['Close'], 14)
    
    # Show last 10 records
    print("\nRecent Indicator Values:")
    print("-" * 65)
    print(f"{'Time':<20} | {'Price':<10} | {'SMA(14)':<10} | {'RSI(14)':<10}")
    print("-" * 65)
    
    for index, row in df.tail(10).iterrows():
        time_str = index.strftime('%Y-%m-%d %H:%M')
        price = row['Close']
        sma = row['SMA_14']
        rsi = row['RSI_14']
        
        sma_str = f"{sma:.2f}" if not np.isnan(sma) else "NaN"
        rsi_str = f"{rsi:.2f}" if not np.isnan(rsi) else "NaN"
        
        # Add a signal interpretation for demo
        signal = ""
        if rsi > 70: signal = "(Overbought)"
        elif rsi < 30: signal = "(Oversold)"
        
        print(f"{time_str:<20} | ${price:<9.2f} | ${sma_str:<9} | {rsi_str:<6} {signal}")

if __name__ == "__main__":
    demo_indicators()
