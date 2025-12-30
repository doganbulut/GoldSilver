import threading
import time
import requests
from datetime import datetime

class PriceMonitor:
    def __init__(self, source="binance"):
        self.source = source
        self.gold_symbol = "GC=F"
        self.silver_symbol = "SI=F"
        self.platinum_symbol = "PL=F"
        self.palladium_symbol = "PA=F"
        
        # Binance Symbols
        self.bin_gold = "PAXGUSDT"
        self.bin_silver = "XAGUSDT"

        self.running = False
        self.thread = None
        self.callbacks = []
        self.last_prices = {
            "gold": None,
            "silver": None,
            "platinum": None,
            "palladium": None
        }
        self.history = {} # Store list of {"t": timestamp_ms, "y": price}

        self.update_event = threading.Event()

    def set_source(self, source):
        if self.source != source:
            self.source = source
            if hasattr(self, 'update_event'):
                self.update_event.set()

    def start(self, interval=60):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, args=(interval,), daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if hasattr(self, 'update_event'):
            self.update_event.set()
        if self.thread:
            self.thread.join(timeout=1.0)

    def add_callback(self, callback):
        """Callback function to be called when prices are updated."""
        self.callbacks.append(callback)

    def _get_binance_data(self, symbol):
        try:
            # Fetch 1m klines for last 24h (1440 mins)
            # Limit to 1000 to be safe with response size, or 1440 if allowed.
            url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=1m&limit=1000"
            r = requests.get(url, timeout=5)
            data = r.json()
            
            if not isinstance(data, list): return []

            history = []
            # Binance format: [open_time, open, high, low, close, ...]
            for candle in data:
                ts = candle[0] # ms
                close_price = float(candle[4])
                history.append({"t": ts, "y": close_price})
            
            return history
        except Exception as e:
            print(f"Binance Error ({symbol}): {e}")
            return []

    def _get_yahoo_data(self, symbol):
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1m&range=1d"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            r = requests.get(url, headers=headers, timeout=5)
            data = r.json()
            
            result = data['chart']['result'][0]
            timestamps = result['timestamp']
            quotes = result['indicators']['quote'][0]['close']
            
            history = []
            for t, c in zip(timestamps, quotes):
                if c is not None:
                    history.append({"t": t * 1000, "y": c}) # Convert s to ms
            return history
        except Exception as e:
            # print(f"Yahoo Error ({symbol}): {e}") # Silent error or debug
            return []

    def _monitor_loop(self, interval):
        while self.running:
            try:
                gold_hist = []
                silver_hist = []
                platinum_hist = []
                palladium_hist = []

                if self.source == "binance":
                    # Binance Mode (Gold only, Silver/Pt/Pd fallback to Yahoo)
                    gold_hist = self._get_binance_data(self.bin_gold)
                    # silver_hist = self._get_binance_data(self.bin_silver)
                    
                    # Fallback for others
                    silver_hist = self._get_yahoo_data(self.silver_symbol)
                    platinum_hist = self._get_yahoo_data(self.platinum_symbol)
                    palladium_hist = self._get_yahoo_data(self.palladium_symbol)
                else:
                    # Yahoo Mode
                    gold_hist = self._get_yahoo_data(self.gold_symbol)
                    silver_hist = self._get_yahoo_data(self.silver_symbol)
                    platinum_hist = self._get_yahoo_data(self.platinum_symbol)
                    palladium_hist = self._get_yahoo_data(self.palladium_symbol)

                # Get Current Prices (Last item)
                current_gold = gold_hist[-1]['y'] if gold_hist else None
                current_silver = silver_hist[-1]['y'] if silver_hist else None
                current_platinum = platinum_hist[-1]['y'] if platinum_hist else None
                current_palladium = palladium_hist[-1]['y'] if palladium_hist else None

                # Update prices
                if current_gold is not None: self.last_prices["gold"] = float(current_gold)
                if current_silver is not None: self.last_prices["silver"] = float(current_silver)
                if current_platinum is not None: self.last_prices["platinum"] = float(current_platinum)
                if current_palladium is not None: self.last_prices["palladium"] = float(current_palladium)
                
                # Store history
                self.history["gold"] = gold_hist
                self.history["silver"] = silver_hist
                self.history["platinum"] = platinum_hist
                self.history["palladium"] = palladium_hist

                # Notify callbacks
                for callback in self.callbacks:
                    callback(self.last_prices, self.history)
                
            except Exception as e:
                print(f"Error fetching prices: {e}")

            # Sleep in chunks
            for _ in range(interval):
                if not self.running:
                    break
                time.sleep(1)
