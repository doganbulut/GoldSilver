import paramiko

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def debug():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        print(f"Connecting to {HOST}...", flush=True)
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        
        print("\n--- 1. SYSTEMCTL STATUS ---", flush=True)
        stdin, stdout, stderr = ssh.exec_command("systemctl status ngrok")
        out = stdout.read().decode('utf-8', errors='replace')
        # Safe print for Windows
        print(out.encode('ascii', 'replace').decode(), flush=True)

        print("\n--- 2. JOURNALCTL LOGS ---", flush=True)
        stdin, stdout, stderr = ssh.exec_command("journalctl -u ngrok --no-pager -n 50")
        out = stdout.read().decode('utf-8', errors='replace')
        print(out.encode('ascii', 'replace').decode(), flush=True)
        
        print("\n--- 3. CONFIG CHECK ---", flush=True)
        # Check where config is stored. usually ~/.config/ngrok/ngrok.yml or standard location
        stdin, stdout, stderr = ssh.exec_command("ls -la /home/db/.config/ngrok/")
        print(stdout.read().decode('utf-8', errors='replace').encode('ascii', 'replace').decode(), flush=True)
        
        stdin, stdout, stderr = ssh.exec_command("cat /home/db/.config/ngrok/ngrok.yml")
        print(stdout.read().decode('utf-8', errors='replace').encode('ascii', 'replace').decode(), flush=True)
        
        ssh.close()
    except Exception as e:
        print(f"Error: {e}", flush=True)

if __name__ == "__main__":
    debug()
