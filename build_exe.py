import os
import shutil
import subprocess
import sys

def build():
    print("=== Start Building APIDocGenerator v2.0 ===")
    
    # 1. 前端 React 編譯
    web_dir = os.path.join(os.getcwd(), "web")
    if not os.path.exists(web_dir):
        print("Error: 'web' directory not found!")
        sys.exit(1)
        
    print("Building React frontend...")
    # 在 Windows 上執行 npm 命令必須設定 shell=True
    res = subprocess.run("npm run build", cwd=web_dir, shell=True)
    if res.returncode != 0:
        print("Error: React build failed!")
        sys.exit(1)
        
    # 2. 轉移編譯靜態資源到後端
    dist_dir = os.path.join(web_dir, "dist")
    static_dir = os.path.join(os.getcwd(), "static")
    
    if os.path.exists(static_dir):
        print("Cleaning up old static directory...")
        shutil.rmtree(static_dir)
        
    print("Copying frontend dist to static directory...")
    shutil.copytree(dist_dir, static_dir)

    # 3. 執行 PyInstaller 打包成單一 EXE
    print("Running PyInstaller...")
    # --windowed 確保不會跳出 CMD 視窗
    # --add-data 的 Windows 語法為 "來源;目標"
    pyinstaller_cmd = (
        "pyinstaller --noconfirm --onefile --windowed "
        "--add-data \"static;static\" "
        "--add-data \"core;core\" "
        "--add-data \"backend;backend\" "
        "--name \"APIDocGenerator_v2.0\" "
        "main.py"
    )
    
    res = subprocess.run(pyinstaller_cmd, shell=True)
    if res.returncode != 0:
        print("Error: PyInstaller execution failed!")
        sys.exit(1)
        
    print("\n=== Build Completed Successfully! ===")
    print("Executable 'APIDocGenerator_v2.0.exe' is available in the 'dist' directory.")

if __name__ == "__main__":
    build()
