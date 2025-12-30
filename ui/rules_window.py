import tkinter as tk
from tkinter import ttk, messagebox

class RulesWindow:
    def __init__(self, parent, db, on_close_callback=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Zamanlı Yüzde Değişim Alarmları")
        self.window.geometry("500x400")
        self.db = db
        self.on_close_callback = on_close_callback
        
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self._init_ui()
        self._load_rules()

    def _init_ui(self):
        # Input Frame
        input_frame = ttk.LabelFrame(self.window, text="Yeni Kural Ekle", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(input_frame, text="Maden:").grid(row=0, column=0, sticky="w")
        self.cmb_metal = ttk.Combobox(input_frame, values=["gold", "silver", "platinum", "palladium"], state="readonly", width=10)
        self.cmb_metal.set("gold")
        self.cmb_metal.grid(row=0, column=1, padx=5)

        ttk.Label(input_frame, text="Süre (Dk):").grid(row=0, column=2, sticky="w")
        self.ent_duration = ttk.Entry(input_frame, width=8)
        self.ent_duration.grid(row=0, column=3, padx=5)

        ttk.Label(input_frame, text="Değişim (%):").grid(row=0, column=4, sticky="w")
        self.ent_percent = ttk.Entry(input_frame, width=8)
        self.ent_percent.grid(row=0, column=5, padx=5)

        ttk.Button(input_frame, text="Ekle", command=self.add_rule).grid(row=0, column=6, padx=10)

        # Info Label
        ttk.Label(input_frame, text="Örn: 30 dk içinde %1 değişim (artış veya düşüş) olursa alarm çal.", foreground="gray").grid(row=1, column=0, columnspan=7, sticky="w", pady=(5,0))

        # List Frame
        list_frame = ttk.Frame(self.window, padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(list_frame, columns=("ID", "Metal", "Duration", "Percent"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Metal", text="Maden")
        self.tree.heading("Duration", text="Süre (Dk)")
        self.tree.heading("Percent", text="Değişim (%)")
        
        self.tree.column("ID", width=30)
        self.tree.column("Metal", width=80)
        self.tree.column("Duration", width=80)
        self.tree.column("Percent", width=80)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscroll=scrollbar.set)

        # Delete Button
        ttk.Button(self.window, text="Seçili Kuralı Sil", command=self.delete_rule).pack(pady=5)

    def _load_rules(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        rules = self.db.get_time_rules()
        for rule in rules:
            # rule: (id, metal, duration, percent)
            self.tree.insert("", tk.END, values=rule)

    def add_rule(self):
        try:
            metal = self.cmb_metal.get()
            duration = int(self.ent_duration.get())
            percent = float(self.ent_percent.get())
            
            if duration <= 0 or percent <= 0:
                raise ValueError("Değerler pozitif olmalı.")

            self.db.add_time_rule(metal, duration, percent)
            self._load_rules()
            
            self.ent_duration.delete(0, tk.END)
            self.ent_percent.delete(0, tk.END)
            
        except ValueError:
            messagebox.showerror("Hata", "Lütfen geçerli sayısal değerler girin.")

    def delete_rule(self):
        selected_item = self.tree.selection()
        if not selected_item:
            return
        
        rule_values = self.tree.item(selected_item)["values"]
        rule_id = rule_values[0]
        
        self.db.delete_time_rule(rule_id)
        self._load_rules()

    def on_close(self):
        if self.on_close_callback:
            self.on_close_callback()
        self.window.destroy()
