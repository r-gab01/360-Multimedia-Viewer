import subprocess
import sys
import platform
import os

def main():
    print("="*50)
    print(" Script di Build per Multimedia Tool - 360 Viewer ")
    print("="*50)
    
    # 1. Installa PyInstaller se non è presente
    try:
        import PyInstaller
        print("[1/3] PyInstaller rilevato.")
    except ImportError:
        print("[1/3] PyInstaller non trovato. Installazione in corso...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("[1/3] PyInstaller installato con successo.")
    
    # 2. Rileva il sistema operativo
    current_os = platform.system()
    print(f"[2/3] Sistema operativo rilevato: {current_os}")
    
    if current_os == "Windows":
        print("      Verrà generato un file .exe per Windows.")
    elif current_os == "Darwin": # Darwin è il nome in codice del kernel macOS
        print("      Verrà generato un file .app per macOS.")
    else:
        print(f"      Attenzione: Sistema operativo {current_os} non ufficialmente testato, proverò a fare la build per Linux.")

    # 3. Preparazione comandi PyInstaller
    pyinstaller_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",         # Crea un singolo file
        "--windowed",        # Nasconde la finestra del terminale all'avvio
        "--name", "MultimediaTool", # Nome dell'eseguibile finale
        "--hidden-import=cv2",      # Forza l'inclusione di cv2
        "--hidden-import=numpy",    # Forza l'inclusione di numpy
        "--hidden-import=PIL"       # Forza l'inclusione di PIL
    ]
    
    # Gestione dell'icona (nella cartella assets)
    icon_path = os.path.join("assets", "360icon.ico")
    if os.path.exists(icon_path):
        pyinstaller_cmd.append(f"--icon={icon_path}")
        pyinstaller_cmd.append(f"--add-data={icon_path}{os.pathsep}assets")
    else:
        print("      Attenzione: File icona non trovato in assets/360icon.ico. L'eseguibile avrà l'icona di default.")

    # Aggiungo il file sorgente
    pyinstaller_cmd.append(os.path.join("src", "multimedia_tool.py"))
    
    print("\n[3/3] Esecuzione di PyInstaller...")
    print("      Comando in esecuzione: " + " ".join(pyinstaller_cmd) + "\n")
    
    # 4. Esecuzione della build
    try:
        subprocess.check_call(pyinstaller_cmd)
        print("\n" + "="*50)
        print("BUILD COMPLETATA CON SUCCESSO! 🎉")
        print("-> Troverai la tua applicazione all'interno della cartella 'dist/'.")
        if current_os == "Darwin":
            print("-> L'applicazione si chiamerà 'MultimediaTool.app'")
        else:
            print("-> L'applicazione si chiamerà 'MultimediaTool.exe'")
        print("="*50)
    except subprocess.CalledProcessError as e:
        print(f"\n[!] Errore durante la compilazione: {e}")

if __name__ == "__main__":
    main()
