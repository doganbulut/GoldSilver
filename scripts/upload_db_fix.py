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
        
        # Upload database.py
        print("Uploading fixed database.py...", flush=True)
        sftp.put("database.py", f"{REMOTE_PATH}/database.py")
        sftp.close()
        
        # Restart Service
        print("Restarting Service...", flush=True)
        ssh.exec_command("sudo systemctl restart goldsilver.service")
        
        # Check Status
        print("Check if port 5000 opens...", flush=True)
        # Give it a few seconds
        import time
        time.sleep(5)
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 5000")
        print(stdout.read().decode(), flush=True)
        
        ssh.close()
    except Exception as e:
        print(f"Error: {e}", flush=True)

if __name__ == "__main__":
    upload_fix()
