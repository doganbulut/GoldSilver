import json

def check_json():
    try:
        with open("binance_futures_tickers.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            
        print(f"Total symbols: {len(data)}")
        
        xag_found = [s['symbol'] for s in data if 'XAG' in s['symbol']]
        silver_found = [s['symbol'] for s in data if 'SILVER' in s['symbol']]
        xau_found = [s['symbol'] for s in data if 'XAU' in s['symbol']]
        
        print(f"XAG Symbols: {xag_found}")
        print(f"SILVER Symbols: {silver_found}")
        print(f"XAU Symbols: {xau_found}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_json()
