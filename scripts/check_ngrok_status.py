import paramiko

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def check():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        print(f"Connecting to {HOST}...", flush=True)
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        
        # Check Version
        stdin, stdout, stderr = ssh.exec_command("ngrok version")
        version = stdout.read().decode().strip()
        print(f"Ngrok Version: {version}", flush=True)
        
        # Check Service
        stdin, stdout, stderr = ssh.exec_command("systemctl is-active ngrok")
        status = stdout.read().decode().strip()
        print(f"Service Status: {status}", flush=True)
        
        ssh.close()
    except Exception as e:
        print(f"Error: {e}", flush=True)

if __name__ == "__main__":
    check()
