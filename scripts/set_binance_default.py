from database import Database

def set_binance():
    db = Database()
    print("Setting data_source to 'binance'...")
    db.save_config("data_source", "binance")
    
    current = db.get_config("data_source")
    print(f"Current data_source in DB: {current}")

if __name__ == "__main__":
    set_binance()
