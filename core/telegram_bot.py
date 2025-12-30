import telebot
import threading
import time

class TelegramBot:
    def __init__(self, token, allowed_chat_id, controller):
        self.token = token
        self.allowed_chat_id = str(allowed_chat_id)
        self.controller = controller
        self.bot = telebot.TeleBot(token)
        self.is_running = False

        # Register handlers
        self.bot.message_handler(commands=['start', 'help'])(self.handle_start)
        self.bot.message_handler(commands=['fiyat', 'fiyatlar'])(self.handle_prices)
        self.bot.message_handler(commands=['durum'])(self.handle_status)
        self.bot.message_handler(commands=['sustur'])(self.handle_mute)
        self.bot.message_handler(commands=['ac', 'aktif'])(self.handle_unmute)
        self.bot.message_handler(commands=['takip'])(self.handle_tracking)
        self.bot.message_handler(func=lambda m: True)(self.handle_text)

    def start(self):
        if not self.is_running:
            self.is_running = True
            threading.Thread(target=self._run_polling, daemon=True).start()

    def _run_polling(self):
        print("Telegram Bot Polling Başlatıldı...")
        while self.is_running:
            try:
                self.bot.polling(non_stop=True, interval=2, timeout=20)
            except Exception as e:
                print(f"Telegram Polling Hatası: {e}")
                time.sleep(5) # Wait before retry

    def stop(self):
        self.is_running = False
        self.bot.stop_polling()

    def _check_auth(self, message):
        # Only allow configured chat_id
        if str(message.chat.id) != self.allowed_chat_id:
            self.bot.reply_to(message, "Yetkisiz erişim! Bu bot özeldir.")
            print(f"Yetkisiz Telegram Eriyimi: {message.chat.id}")
            return False
        return True

    def handle_start(self, message):
        if not self._check_auth(message): return
        help_text = """
Merhaba! GoldSilver Takip Botu Komutları:

/fiyat - Anlık fiyatları göster
/durum - Uygulama durumunu göster
/sustur [metal] - Alarmı sustur (örn: /sustur altin)
/ac [metal] - Alarmı aç (örn: /ac altin)
/takip baslat - Takibi başlat
/takip durdur - Takibi durdur
"""
        self.bot.reply_to(message, help_text)

    def handle_prices(self, message):
        if not self._check_auth(message): return
        
        prices = self.controller.monitor.get_current_prices()
        if not prices:
            self.bot.reply_to(message, "Fiyatlar henüz alınamadı.")
            return

        msg = "📊 *Anlık Fiyatlar*\n"
        for metal, price in prices.items():
            if price:
                msg += f"• {metal.title()}: ${price:.2f}\n"
        
        self.bot.reply_to(message, msg, parse_mode="Markdown")

    def handle_status(self, message):
        if not self._check_auth(message): return
        
        status = "🟢 Takip Aktif" if self.controller.app.is_monitoring else "🔴 Takip Durduruldu"
        muted = self.controller.muted_metals.keys()
        
        msg = f"Durum: {status}\n"
        if muted:
            msg += f"Susturulmuş: {', '.join(muted)}\n"
        else:
            msg += "Susturulmuş alarm yok."
            
        self.bot.reply_to(message, msg)

    def handle_mute(self, message):
        if not self._check_auth(message): return
        
        try:
            cmd = message.text.split()
            if len(cmd) < 2:
                self.bot.reply_to(message, "Hangi metali susturayım? Örn: /sustur altin")
                return
            
            metal_input = cmd[1].lower()
            # Map input to metal keys
            mapping = {"altin": "gold", "gold": "gold", "gumus": "silver", "silver": "silver", "platin": "platinum", "paladyum": "palladium"}
            metal = mapping.get(metal_input)
            
            if metal:
                # Call GUI mute method via controller if possible, or direct controller mute
                # Best to go via GUI if possible to update button state
                # BUT request is coming from thread. Updating GUI from thread needs care (e.g. root.after)
                # Let's call controller method which schedules GUI update
                self.controller.remote_mute(metal, True)
                self.bot.reply_to(message, f"{metal.title()} alarmı susturuldu.")
            else:
                self.bot.reply_to(message, "Geçersiz metal ismi.")
        except Exception as e:
             self.bot.reply_to(message, f"Hata: {e}")

    def handle_unmute(self, message):
        if not self._check_auth(message): return
        
        try:
            cmd = message.text.split()
            if len(cmd) < 2:
                self.bot.reply_to(message, "Hangi metali açayım? Örn: /ac altin")
                return
            
            metal_input = cmd[1].lower()
            mapping = {"altin": "gold", "gold": "gold", "gumus": "silver", "silver": "silver", "platin": "platinum", "paladyum": "palladium"}
            metal = mapping.get(metal_input)
            
            if metal:
                self.controller.remote_mute(metal, False)
                self.bot.reply_to(message, f"{metal.title()} alarmı aktif edildi.")
            else:
                self.bot.reply_to(message, "Geçersiz metal ismi.")
        except Exception as e:
             self.bot.reply_to(message, f"Hata: {e}")

    def handle_tracking(self, message):
        if not self._check_auth(message): return
        
        cmd = message.text.split()
        if len(cmd) < 2:
            self.bot.reply_to(message, "Komut belirtin: /takip baslat veya /takip durdur")
            return
            
        subcmd = cmd[1].lower()
        if subcmd == "baslat":
            if not self.controller.app.is_monitoring:
                self.controller.remote_toggle_monitoring(True)
                self.bot.reply_to(message, "Takip başlatıldı.")
            else:
                self.bot.reply_to(message, "Zaten çalışıyor.")
        elif subcmd == "durdur":
             if self.controller.app.is_monitoring:
                self.controller.remote_toggle_monitoring(False)
                self.bot.reply_to(message, "Takip durduruldu.")
             else:
                self.bot.reply_to(message, "Zaten durmuş.")

    def handle_text(self, message):
        if not self._check_auth(message): return
        
        text = message.text.lower().strip()
        if text in ["ok", "tamam"]:
             # Mute all metals
             metals = ["gold", "silver", "platinum", "palladium"]
             for m in metals:
                 self.controller.remote_mute(m, True)
             
             self.bot.reply_to(message, "✅ Anlaşıldı. Tüm alarmlar susturuldu.")
        elif text in ["help", "yardim", "komutlar", "bilgi"]:
             self.handle_start(message)
        else:
             # Ignore other text or show partial help
             pass
