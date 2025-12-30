import yfinance as yf
import pandas as pd

def fetch_gold_data():
    print("Veri çekiliyor: Altın (GC=F)...")
    ticker = yf.Ticker("GC=F")
    
    # Son 1 günlük veriyi 1 dakikalık aralıklarla çekmeye çalışalım (eğer mümkünse)
    # yfinance '1d' periyodu için '1m' interval'i destekler ancak piyasa kapalıysa son işlem gününü getirir.
    # Varsayılan interval '1d' çekilirse sadece tek satır gelir. 
    # Uygulamada price_monitor.py: gold_ticker.history(period="1d") kullanıyor.
    # Varsayılan interval (interval="1m" belirtilmezse) günlüktür.
    # Fakat PriceMonitor interval belirtmiyor, demek ki sadece son günün kapanışını alıyor sanabiliriz?
    # Bir kontrol edelim: price_monitor.py'de interval belirtilmemiş.
    # Eğer interval belirtilmezse yfinance günlük veri döner.
    # Ancak kodda 'Close'.iloc[-1] kullanıyor, yani son kapanış.
    
    # Kullanıcı "geçmişe yönelik stoploss" sordu. check_time_rules fonksiyonuna bakalım.
    # monitor_core.py: 
    # df = history[metal]
    # target_time = pd.Timestamp.now(...) - ...
    # past_data = df[df.index <= target_time]
    
    # EĞER price_monitor.py interval belirtmiyorsa, history sadece o GÜNÜN tek bir satırını (veya az sayıda satırı) içerir.
    # Bu durumda saatlik/dakikalık stoploss çalışmaz!
    # Hemen price_monitor.py'yi kontrol edelim.
    
    # price_monitor.py:
    # gold_hist = gold_ticker.history(period="1d") --> Default interval="1d".
    # Bu durumda elimizde sadece günlük mumlar olur. Dakikalık analiz YAPILAMAZ.
    # Demek ki ya ben yanlış hatırlıyorum ya da burada bir mantık hatası var.
    # Gelin önce varsayılanı bir görelim.
    
    hist = ticker.history(period="1d")
    print(f"\nVarsayılan (period='1d'):\n{hist}")
    
    print("\n------------------------------------------------\n")
    
    # Bir de 1 dakikalık veri ile deneyelim (Doğrusu bu olmalıydı)
    hist_1m = ticker.history(period="1d", interval="1m")
    print(f"1 Dakikalık Aralıklarla (period='1d', interval='1m'):\n(Son 5 satır)")
    print(hist_1m.tail())
    
    if hist_1m.empty:
        print("\nUYARI: 1 dakikalık veri boş döndü. Piyasa kapalı olabilir.")

if __name__ == "__main__":
    fetch_gold_data()
