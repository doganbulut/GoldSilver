
import paramiko
import time

import os
def get_cred(p): return os.getenv(p) or input(f"Enter {p}: ")

HOST = get_cred("PI_HOST")
USER = os.getenv("PI_USER") or input("Enter User (default pi): ") or "pi"
PASS = get_cred("PI_PASS")

def fix():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        print(f"Connecting to {HOST}...", flush=True)
        ssh.connect(HOST, username=USER, password=PASS, timeout=10)
        
        # 1. Find Ngrok Path
        print("Finding Ngrok path...", flush=True)
        stdin, stdout, stderr = ssh.exec_command("which ngrok")
        ngrok_path = stdout.read().decode().strip()
        
        if not ngrok_path:
             stdin, stdout, stderr = ssh.exec_command("find /usr -name ngrok -type f 2>/dev/null | head -n 1")
             ngrok_path = stdout.read().decode().strip()

        print(f"Ngrok found at: {ngrok_path}", flush=True)
        
        if not ngrok_path:
            print("ERROR: Could not find ngrok binary anywhere.", flush=True)
            return

        # 2. Update Service File
        print(f"Updating service file to use {ngrok_path}...", flush=True)
        
        # Read existing file to check content first? No, we know the line.
        # Use sed to replace ExecStart line.
        # ExecStart=/usr/bin/ngrok http ... -> ExecStart={ngrok_path} http ...
        # We need to be careful with sed delimiters if path has slashes. Use | as delimiter.
        
        DOMAIN = get_cred("NGROK_DOMAIN")
        cmd = f"sudo sed -i 's|ExecStart=.*|ExecStart={ngrok_path} http --domain={DOMAIN} 5000|g' /etc/systemd/system/ngrok.service"
        
        # Helper to run sudo cmd with pass
        full_cmd = f"echo {PASS} | sudo -S {cmd}"
        ssh.exec_command(full_cmd)
        
        # 3. Reload and Restart
        print("Reloading Daemon...", flush=True)
        ssh.exec_command(f"echo {PASS} | sudo -S systemctl daemon-reload")
        
        print("Restarting Ngrok...", flush=True)
        ssh.exec_command(f"echo {PASS} | sudo -S systemctl restart ngrok")
        
        time.sleep(3)
        
        # 4. Check Status
        print("Checking Status...", flush=True)
        stdin, stdout, stderr = ssh.exec_command("systemctl is-active ngrok")
        status = stdout.read().decode().strip()
        print(f"New Status: {status}", flush=True)
        
        ssh.close()
        
    except Exception as e:
        print(f"Error: {e}", flush=True)

if __name__ == "__main__":
    fix()
