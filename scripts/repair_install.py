import paramiko
import os

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")
REMOTE_PATH = "/home/db/goldsilver"

def repair():
    print(f"Connecting to {HOST}...", flush=True)
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        sftp = ssh.open_sftp()
        
        # Upload modified monitor_core.py
        print("Uploading patched monitor_core.py...", flush=True)
        sftp.put("monitor_core.py", f"{REMOTE_PATH}/monitor_core.py")
        sftp.close()
        
        # Install critical deps
        print("Installing critical dependencies (skipping pygame for speed)...", flush=True)
        # We use the venv pip
        cmd = f"{REMOTE_PATH}/venv/bin/pip install flask requests gTTS pyTelegramBotAPI"
        stdin, stdout, stderr = ssh.exec_command(cmd)
        
        while True:
            line = stdout.readline()
            if not line: break
            print(line, end="", flush=True)
            
        # Restart Service
        print("\nRestarting Service...", flush=True)
        ssh.exec_command("sudo systemctl restart goldsilver.service")
        
        # Check Status
        print("Checking Status...", flush=True)
        stdin, stdout, stderr = ssh.exec_command("sudo systemctl show -p ActiveState goldsilver.service")
        out = stdout.read().decode('utf-8', errors='ignore').strip()
        print(f"Service State: {out}", flush=True)
        
        ssh.close()
    except Exception as e:
        print(f"Error: {e}", flush=True)

if __name__ == "__main__":
    repair()
