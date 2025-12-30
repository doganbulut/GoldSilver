import paramiko

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def check_logs():
    print(f"Connecting to {HOST}...", flush=True)
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        
        print("\n--- Fetching Service Logs ---", flush=True)
        # Fetch last 50 lines of logs
        stdin, stdout, stderr = ssh.exec_command("sudo journalctl -u goldsilver.service -n 50 --no-pager")
        out = stdout.read().decode('utf-8', errors='ignore')
        print(out, flush=True)
        
        ssh.close()
    except Exception as e:
        print(f"Connection failed: {e}", flush=True)

if __name__ == "__main__":
    check_logs()
