import tkinter as tk
from tkinter import ttk, messagebox

class GoldSilverApp:
    def __init__(self, root, start_callback, stop_callback, open_rules_callback, mute_callback, settings_callback):
        self.root = root
        self.root.title("Değerli Maden Takip & Alarm")
        self.root.geometry("600x650")
        
        self.start_callback = start_callback
        self.stop_callback = stop_callback
        self.open_rules_callback = open_rules_callback
        self.open_settings_callback = settings_callback
        self.mute_callback = mute_callback
        self.is_monitoring = False

        self.last_prices = {
            "gold": 0.0,
            "silver": 0.0,
            "platinum": 0.0,
            "palladium": 0.0
        }
        
        # References to input widgets to lock/unlock
        self.input_widgets = []
        # Store entry widgets in dictionaries for easy access: self.entries[metal][type]
        self.entries = {
            "gold": {}, "silver": {}, "platinum": {}, "palladium": {}
        }
        self.labels = {}
        self.alarm_type_labels = {} 
        self.frame_references = {} # To change background if needed
        self.blink_ids = {} # Store 'after' IDs to cancel blink
        self.alert_colors = {} # Store color for each metal blink (red or green)
        self.mute_buttons = {} # Store mute button references

        self._init_ui()

    def _init_ui(self):
        style = ttk.Style()
        style.configure("Header.TLabel", font=("Arial", 12, "bold"))
        
        # Main container with padding
        main_container = ttk.Frame(self.root, padding="10")
        main_container.pack(fill=tk.BOTH, expand=True)

        # Create 2x2 Grid
        # Row 0: Gold | Silver
        # Row 1: Platinum | Palladium
        
        self._create_metal_frame(main_container, "gold", "ALTIN (Gold)", 0, 0)
        self._create_metal_frame(main_container, "silver", "GÜMÜŞ (Silver)", 0, 1)
        self._create_metal_frame(main_container, "platinum", "PLATİN (Platinum)", 1, 0)
        self._create_metal_frame(main_container, "palladium", "PALADYUM (Palladium)", 1, 1)

        # Control Section (Bottom)
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.btn_toggle = ttk.Button(control_frame, text="Takibi Başlat", command=self.toggle_monitoring)
        self.btn_toggle.pack(side=tk.TOP, pady=5)

        self.btn_rules = ttk.Button(control_frame, text="Zamanlı Alarmlar", command=self.open_rules_callback)
        self.btn_rules.pack(side=tk.TOP, pady=5)

        self.btn_settings = ttk.Button(control_frame, text="Genel Ayarlar", command=self.open_settings_callback)
        self.btn_settings.pack(side=tk.TOP, pady=5)

        # Status Bar
        self.status_var = tk.StringVar()
        self.status_var.set("Durum: Hazır")
        obs_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor="w")
        obs_bar.pack(side=tk.BOTTOM, fill=tk.X)

        obs_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.images = {} # Keep references to prevent GC

    def _create_metal_frame(self, parent, metal_key, title, row, col):
        frame = ttk.LabelFrame(parent, text=title, padding="10")
        frame.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
        self.frame_references[metal_key] = frame
        
        # Configure weight for resizing
        parent.grid_columnconfigure(col, weight=1)
        parent.grid_rowconfigure(row, weight=1)

        # Image/Logo
        try:
            # Use relative path or absolute if needed. 
            image_path = f"assets/{metal_key}.png"
            # Resize image if possible? Tkinter PhotoImage doesn't resize easily without PIL.
            # Assuming generated images are reasonable or we just show them.
            # Generated images might be large (1024x1024). We need to resize them.
            # Since we don't have PIL installed in environment (maybe), let's check.
            # If standard PhotoImage, we can subsample.
            
            img = tk.PhotoImage(file=image_path)
            # Simple subsample to make it icon size (e.g. 64x64 or 100x100)
            # Original is likely 1024. 1024/16 = 64. Using 8 -> 128px (larger to be sure)
            img = img.subsample(8, 8) 
            
            print(f"DEBUG: Logo loaded for {metal_key}")
            self.images[metal_key] = img
            lbl_img = ttk.Label(frame, image=img)
            lbl_img.grid(row=0, column=0, rowspan=4, padx=5, sticky="n")
            
            # Adjust column indices for other widgets
            col_offset = 1
        except Exception as e:
            print(f"Logo yüklenemedi ({metal_key}): {e}")
            col_offset = 0

        # Price Label
        lbl_price = ttk.Label(frame, text="Fiyat: ...", foreground="blue", font=("Arial", 11, "bold"))
        lbl_price.grid(row=0, column=col_offset, columnspan=2, pady=(0, 2), sticky="w")
        self.labels[metal_key] = lbl_price

        # Alarm Type Label
        lbl_alarm = ttk.Label(frame, text="", foreground="red", font=("Arial", 9, "bold"))
        lbl_alarm.grid(row=1, column=col_offset, columnspan=2, pady=(0, 5), sticky="w")
        self.alarm_type_labels[metal_key] = lbl_alarm

        # Mute/Stop Button
        btn_mute = ttk.Button(frame, text="Alarmı Sustur", command=lambda m=metal_key: self.mute_alarm(m))
        btn_mute.grid(row=2, column=col_offset, columnspan=2, sticky="ew", pady=(0,5))
        self.mute_buttons[metal_key] = btn_mute
        
        # Adjust input rows index since we inserted rows
        input_start_row = 3

        # Inputs
        self._add_input_row(frame, metal_key, "high", "Üst Limit ($):", input_start_row, col_offset)
        self._add_input_row(frame, metal_key, "low", "Alt Limit ($):", input_start_row+1, col_offset)
        self._add_input_row(frame, metal_key, "pct", "Değişim (%):", input_start_row+2, col_offset)

    def _add_input_row(self, parent, metal_key, setting_key, label_text, row, col_offset=0):
        ttk.Label(parent, text=label_text).grid(row=row, column=col_offset, sticky="w", pady=2)
        entry = ttk.Entry(parent, width=10)
        entry.grid(row=row, column=col_offset+1, sticky="e", pady=2)
        
        self.entries[metal_key][setting_key] = entry
        self.input_widgets.append(entry)

    def toggle_monitoring(self):
        if not self.is_monitoring:
            try:
                self.start_callback()
                self.is_monitoring = True
                self.btn_toggle.config(text="Takibi Durdur")
                self.status_var.set("Durum: İzleniyor...")
                self._lock_inputs(True)
            except Exception as e:
                messagebox.showerror("Hata", str(e))
        else:
            self.stop_callback()
            self.is_monitoring = False
            self.btn_toggle.config(text="Takibi Başlat")
            self.status_var.set("Durum: Durduruldu")
            self._lock_inputs(False)

    def _lock_inputs(self, lock):
        state = "disabled" if lock else "normal"
        for widget in self.input_widgets:
            widget.config(state=state)

    def update_prices(self, prices):
        self.root.after(0, self._update_ui_prices, prices)

    def _update_ui_prices(self, prices):
        for metal, price in prices.items():
            if price and metal in self.labels:
                self.labels[metal].config(text=f"Fiyat: ${price:.2f}")

    def mute_alarm(self, metal):
        self.stop_blink(metal)
        if metal in self.alarm_type_labels:
            self.alarm_type_labels[metal].config(text="")
        
        # Toggle button text and state
        if metal in self.mute_buttons:
            btn = self.mute_buttons[metal]
            current_text = btn.cget("text")
            
            if current_text == "Alarmı Sustur":
                # Mute it
                btn.config(text="Alarmı Aktif Et")
                # Maybe change style to indicate it's disabled/muted (optional, standard button doesn't support bg color easily in all themes)
                self.mute_callback(metal, True) # True = Muted
            else:
                # Unmute it
                btn.config(text="Alarmı Sustur")
                self.mute_callback(metal, False) # False = Unmuted

    def stop_blink(self, metal):
        if metal in self.blink_ids:
            self.root.after_cancel(self.blink_ids[metal])
            del self.blink_ids[metal]
        
        # Reset colors
        if metal in self.labels:
            self.labels[metal].config(foreground="blue", background=self.root.cget("background")) # or default frame bg
        
        # Reset frame background? Tkinter default
        if metal in self.frame_references:
            # We didn't change frame bg, just label.
            pass

    def show_alert(self, metal, alert_type_text, color="red"):
        """
        alert_type_text: "PRICE" or "STOP LOSS" or "NORM"
        color: "red" or "green"
        """
        if metal not in self.entries: return
        
        # If already blinking with same type, do nothing?
        # But we want to ensure it keeps blinking.
        
        label = self.labels.get(metal)
        if not label: return
        
        alarm_label = self.alarm_type_labels.get(metal)
        if alarm_label:
            alarm_label.config(text=alert_type_text, foreground=color)

        self.alert_colors[metal] = color

        # Start blinking if not already
        if metal not in self.blink_ids:
             self._blink_loop(metal, True) # Start with state=True (Alert Color)

    def _blink_loop(self, metal, state):
        label = self.labels.get(metal)
        if not label: return
        
        target_color = self.alert_colors.get(metal, "red") # default red
        
        fg = "white" if state else target_color
        bg = target_color if state else "white"
        
        label.config(foreground=fg, background=bg)
        
        # Schedule next
        self.blink_ids[metal] = self.root.after(500, lambda: self._blink_loop(metal, not state))

    def get_settings(self):
        settings = {}
        for metal, inputs in self.entries.items():
            settings[metal] = {
                "high": self._get_float(inputs["high"]),
                "low": self._get_float(inputs["low"]),
                "pct": self._get_float(inputs["pct"])
            }
        return settings

    def _get_float(self, entry):
        try:
            val = entry.get()
            return float(val) if val else None
        except ValueError:
            return None

    def set_settings(self, settings):
        """Populate inputs with given settings."""
        for metal, values in settings.items():
            if metal in self.entries:
                inputs = self.entries[metal]
                if "high" in values and values["high"] is not None:
                    inputs["high"].delete(0, tk.END)
                    inputs["high"].insert(0, str(values["high"]))
                if "low" in values and values["low"] is not None:
                    inputs["low"].delete(0, tk.END)
                    inputs["low"].insert(0, str(values["low"]))
                    inputs["pct"].delete(0, tk.END)
                    inputs["pct"].insert(0, str(values["pct"]))

class SettingsWindow:
    def __init__(self, root, db, telegram_test_callback=None):
        self.window = tk.Toplevel(root)
        self.window.title("Genel Ayarlar")
        self.window.geometry("450x450")
        self.db = db
        self.telegram_test_callback = telegram_test_callback

        frame = ttk.Frame(self.window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        # TTS Settings
        ttk.Label(frame, text="Ses Ayarları", font=("Arial", 11, "bold")).pack(pady=(0,10), anchor="w")
        
        self.var_tts = tk.BooleanVar()
        tts_val = self.db.get_config("tts_enabled")
        self.var_tts.set(True if tts_val is None or tts_val == "1" else False)
        
        self.var_sound = tk.BooleanVar()
        snd_val = self.db.get_config("sound_enabled")
        self.var_sound.set(True if snd_val is None or snd_val == "1" else False)

        chk_tts = ttk.Checkbutton(frame, text="Sesli Bildirimleri (TTS) Etkinleştir", variable=self.var_tts)
        chk_tts.pack(anchor="w", pady=(0, 5))
        
        chk_snd = ttk.Checkbutton(frame, text="Ses Efektlerini (WAV) Etkinleştir", variable=self.var_sound)
        chk_snd.pack(anchor="w", pady=(0, 20))

        ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Telegram Settings
        ttk.Label(frame, text="Telegram Bildirim Ayarları", font=("Arial", 11, "bold")).pack(pady=(0,10), anchor="w")

        self.var_telegram = tk.BooleanVar()
        tel_val = self.db.get_config("telegram_enabled")
        self.var_telegram.set(True if tel_val is None or tel_val == "1" else False)

        chk_tel = ttk.Checkbutton(frame, text="Telegram Bildirimlerini Etkinleştir", variable=self.var_telegram)
        chk_tel.pack(anchor="w", pady=(0, 10))

        # Token
        ttk.Label(frame, text="Bot Token:").pack(anchor="w")
        self.entry_token = ttk.Entry(frame, width=40)
        self.entry_token.pack(fill=tk.X, pady=(0, 10))

        # Chat ID
        ttk.Label(frame, text="Chat ID:").pack(anchor="w")
        self.entry_chat_id = ttk.Entry(frame, width=40)
        self.entry_chat_id.pack(fill=tk.X, pady=(0, 15))

        # Load existing telegram config
        token = self.db.get_config("telegram_token")
        chat_id = self.db.get_config("telegram_chat_id")
        if token: self.entry_token.insert(0, token)
        if chat_id: self.entry_chat_id.insert(0, chat_id)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=10)

        ttk.Button(btn_frame, text="Test Et (Telegram)", command=self.test_telegram).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Kaydet", command=self.save_settings).pack(side=tk.RIGHT, padx=5)

        # Help
        help_text = "Telegram Bot: @BotFather -> /newbot\nID: @userinfobot -> Id"
        ttk.Label(frame, text=help_text, foreground="gray", font=("Arial", 9)).pack(side=tk.BOTTOM, pady=10)

    def save_settings(self):
        # Save TTS
        tts_enabled = "1" if self.var_tts.get() else "0"
        self.db.save_config("tts_enabled", tts_enabled)

        # Save Sound
        sound_enabled = "1" if self.var_sound.get() else "0"
        self.db.save_config("sound_enabled", sound_enabled)

        # Save Telegram
        telegram_enabled = "1" if self.var_telegram.get() else "0"
        self.db.save_config("telegram_enabled", telegram_enabled)

        token = self.entry_token.get().strip()
        chat_id = self.entry_chat_id.get().strip()
        
        self.db.save_config("telegram_token", token)
        self.db.save_config("telegram_chat_id", chat_id)
        
        messagebox.showinfo("Başarılı", "Tüm ayarlar kaydedildi.\nDeğişikliklerin etkili olması için bazı durumlarda yeniden başlatma gerekebilir.")
        
    def test_telegram(self):
        token = self.entry_token.get().strip()
        chat_id = self.entry_chat_id.get().strip()
        if not token or not chat_id:
            messagebox.showerror("Hata", "Lütfen Token ve Chat ID giriniz.")
            return
        
        if self.telegram_test_callback:
            success, msg = self.telegram_test_callback(token, chat_id)
            if success:
                messagebox.showinfo("Başarılı", "Test mesajı gönderildi!")
            else:
                messagebox.showerror("Hata", f"Mesaj gönderilemedi: {msg}")
