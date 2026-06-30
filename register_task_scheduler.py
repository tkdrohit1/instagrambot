import os
import subprocess
import sys

def register_tasks():
    print("=" * 80)
    print("       WINDOWS TASK SCHEDULER REGISTRATION")
    print("=" * 80)
    print("This script will register the Instagram posting bot as two native Windows tasks.")
    print("This ensures that posts run twice a day automatically and will survive")
    print("any system restarts, terminal closures, or user logouts.")
    print("-" * 80)
    
    project_dir = os.path.abspath(os.getcwd())
    python_exe = os.path.join(project_dir, "venv", "Scripts", "python.exe")
    
    if not os.path.exists(python_exe):
        print(f"Error: Python executable not found at: {python_exe}")
        print("Please ensure your virtual environment (venv) is active and installed.")
        return False
        
    print(f"Project Folder: {project_dir}")
    print(f"Python path: {python_exe}")
    
    # Task Names
    morning_task_name = "InstagramBot_Morning"
    evening_task_name = "InstagramBot_Evening"
    
    # Task Commands
    # We use cmd.exe /c to change directory and execute the script silently in the background
    morning_cmd = f'cmd.exe /c "cd /d {project_dir} && .\\venv\\Scripts\\python.exe main.py --run-now --mode=carousel"'
    evening_cmd = f'cmd.exe /c "cd /d {project_dir} && .\\venv\\Scripts\\python.exe main.py --run-now --mode=infographic"'
    
    # 1. Unregister any existing tasks first to prevent duplicates
    print("\nCleaning up any existing tasks...")
    for t_name in [morning_task_name, evening_task_name]:
        try:
            subprocess.run(["schtasks", "/delete", "/tn", t_name, "/f"], 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
            
    # 2. Register Morning Task (9:00 AM Daily)
    print("\nRegistering Morning Task (9:00 AM - Carousel mode)...")
    morning_register_cmd = [
        "schtasks", "/create",
        "/tn", morning_task_name,
        "/tr", morning_cmd,
        "/sc", "daily",
        "/st", "09:00",
        "/f" # force overwrite
    ]
    
    # 3. Register Evening Task (6:00 PM - Infographic mode)
    print("Registering Evening Task (6:00 PM - Infographic mode)...")
    evening_register_cmd = [
        "schtasks", "/create",
        "/tn", evening_task_name,
        "/tr", evening_cmd,
        "/sc", "daily",
        "/st", "18:00",
        "/f" # force overwrite
    ]
    
    # Run creation
    try:
        r_morning = subprocess.run(morning_register_cmd, capture_output=True, text=True)
        r_evening = subprocess.run(evening_register_cmd, capture_output=True, text=True)
        
        if r_morning.returncode == 0 and r_evening.returncode == 0:
            print("\n" + "=" * 80)
            print("SUCCESS: Windows Task Scheduler jobs registered successfully!")
            print(f"1. {morning_task_name}: Will run DAILY at 9:00 AM (Carousel format)")
            print(f"2. {evening_task_name}: Will run DAILY at 6:00 PM (Infographic format)")
            print("The bot will now survive restarts and run completely in the background!")
            print("=" * 80 + "\n")
            return True
        else:
            print("\nError registering tasks:")
            print(f"Morning error: {r_morning.stderr}")
            print(f"Evening error: {r_evening.stderr}")
            print("Please ensure you are running this terminal as Administrator if registration fails.")
            return False
            
    except Exception as e:
        print(f"\nFailed to execute schtasks command: {e}")
        return False

if __name__ == "__main__":
    success = register_tasks()
    if success:
        sys.exit(0)
    else:
        sys.exit(1)
