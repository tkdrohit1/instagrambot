Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\Rohit\Desktop\instagrampost"
WshShell.Run "cmd /c .\venv\Scripts\python.exe -u main.py >> bot_log.txt 2>&1", 0, False
