import subprocess
import json

def get_running_browsers():
    cmd = [
        "powershell",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'msedge|chrome|google' } | Select-Object ProcessId, Name, CommandLine | ConvertTo-Json"
    ]
    try:
        output = subprocess.check_output(cmd).decode("utf-8", errors="ignore").strip()
        if not output:
            print("No matching processes found.")
            return
            
        # Parse output
        data = json.loads(output)
        if isinstance(data, dict):
            data = [data]
            
        print(f"{'PID':<8} {'Name':<15} {'CommandLine'}")
        print("-" * 120)
        for proc in data:
            pid = proc.get("ProcessId", "")
            name = proc.get("Name", "")
            cmdline = proc.get("CommandLine", "") or ""
            print(f"{pid:<8} {name:<15} {cmdline}")
    except Exception as e:
        print("Error checking processes:", e)

if __name__ == "__main__":
    get_running_browsers()

