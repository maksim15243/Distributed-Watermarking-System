# -*- coding: mbcs -*-
import subprocess
import time
import sys
import os

def run_system():
    # 1. Определяем точный путь к папке, где лежит этот файл (launcher.py)
    project_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Формируем полные пути к скриптам
    slave_path = os.path.join(project_dir, "slave.py")
    master_path = os.path.join(project_dir, "master.py")
    python_exec = sys.executable  # Путь к python.exe

    print(f"--- ЗАПУСК ИЗ ПАПКИ: {project_dir} ---")

    processes = []

    try:
        # 2. Запуск Slave-узлов
        slave_ports = [9001]
        
        for port in slave_ports:
            print(f"[Launcher] Запуск Slave на порту {port}...")
            
            # ВАЖНО: cwd=project_dir говорит питону запускать процесс ИМЕННО в папке проекта
            p = subprocess.Popen(
                [python_exec, slave_path, str(port)],
                cwd=project_dir 
            )
            processes.append(p)

        # Даем время на старт слейвов
        time.sleep(1)

        # 3. Запуск Master-узла
        print("[Launcher] Запуск Master-узла...")
        p_master = subprocess.Popen(
            [python_exec, master_path],
            cwd=project_dir
        )
        processes.append(p_master)

        print("[Launcher] Система работает. Нажмите Ctrl+C в этой консоли для остановки.")
        
        # Ожидание (чтобы скрипт не закрылся сразу)
        for p in processes:
            p.wait()

    except KeyboardInterrupt:
        print("\n[Launcher] Остановка всех процессов...")
        for p in processes:
            p.terminate()
    except Exception as e:
        print(f"[Launcher] Ошибка: {e}")
        for p in processes:
            p.terminate()

if __name__ == "__main__":
    run_system()