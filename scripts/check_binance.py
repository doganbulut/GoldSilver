import requests

def check_binance_symbols():
    candidates = ["XAGUSDT", "XAGUSD", "XAGX", "XAGBUSD", "XAGUSDC"]
    
    print("Direct Check Spot:")
    for c in candidates:
        try:
            r = requests.get(f"https://api.binance.com/api/v3/ticker/price?symbol={c}")
            if r.status_code == 200:
                print(f"[SPOT] FOUND: {c} -> {r.json()}")
            else:
                print(f"[SPOT] Not Found: {c} ({r.status_code})")
        except: pass

    print("\nDirect Check Futures (USDT-M):")
    for c in candidates:
        try:
            r = requests.get(f"https://fapi.binance.com/fapi/v1/ticker/price?symbol={c}")
            if r.status_code == 200:
                print(f"[FUTURES-USDT] FOUND: {c} -> {r.json()}")
            else:
                # print(f"[FUTURES] Not Found: {c}")
                pass
        except: pass
        
    print("\nDirect Check Futures (COIN-M):")
    # COIN-M usually uses pair like XAGUSD_PERP
    coin_candidates = ["XAGUSD_PERP", "XAGUSD_250328"]
    for c in coin_candidates:
        try:
            r = requests.get(f"https://dapi.binance.com/dapi/v1/ticker/price?symbol={c}")
            if r.status_code == 200:
                 print(f"[FUTURES-COIN] FOUND: {c} -> {r.json()}")
        except: pass

if __name__ == "__main__":
    check_binance_symbols()
