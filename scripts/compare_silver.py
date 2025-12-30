import yfinance as yf

def compare_silver():
    print("Gümüş Fiyatları Karşılaştırılıyor...")
    
    # Futures (Vadeli)
    futures = yf.Ticker("SI=F")
    f_hist = futures.history(period="1d")
    f_price = f_hist['Close'].iloc[-1] if not f_hist.empty else "N/A"
    
    # Spot (Anlık Piyasa)
    spot = yf.Ticker("XAG-USD")
    s_hist = spot.history(period="1d")
    s_price = s_hist['Close'].iloc[-1] if not s_hist.empty else "N/A"
    
    print(f"Yahoo Futures (SI=F): ${f_price}")
    print(f"Yahoo Spot (XAGUSD=X): ${s_price}")
    
    if isinstance(f_price, float) and isinstance(s_price, float):
        diff = f_price - s_price
        print(f"Fark: ${diff:.2f}")

if __name__ == "__main__":
    compare_silver()
