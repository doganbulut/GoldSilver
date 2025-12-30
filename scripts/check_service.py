import paramiko
import time

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def check_service():
    print(f"Connecting to {HOST}...", flush=True)
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        
        print("\n--- Checking Service Status ---", flush=True)
        # Check systemd status
        stdin, stdout, stderr = ssh.exec_command("sudo systemctl status goldsilver.service --no-pager")
        status_out = stdout.read().decode()
        print(status_out, flush=True)
        
        print("\n--- Checking Port 5000 ---", flush=True)
        # Check if listening on port 5000
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 5000")
        net_out = stdout.read().decode()
        if net_out:
            print(f"Port 5000 is open:\n{net_out}", flush=True)
        else:
            print("Port 5000 is NOT open yet.", flush=True)

        ssh.close()
    except Exception as e:
        print(f"Connection failed: {e}", flush=True)

if __name__ == "__main__":
    check_service()
