import paramiko

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")
REMOTE_PATH = "/home/db/goldsilver"

def upload_fix():
    print(f"Connecting to {HOST}...", flush=True)
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        sftp = ssh.open_sftp()
        
        # Upload price_monitor.py
        print("Uploading fixed price_monitor.py...", flush=True)
        sftp.put("price_monitor.py", f"{REMOTE_PATH}/price_monitor.py")
        sftp.close()
        
        # Restart Service
        print("Restarting Service...", flush=True)
        ssh.exec_command("sudo systemctl restart goldsilver.service")
        
        print("Done. Please wait 10s for restart.", flush=True)
        ssh.close()
    except Exception as e:
        print(f"Error: {e}", flush=True)

if __name__ == "__main__":
    upload_fix()
