import cv2
import tkinter as tk
from PIL import Image, ImageTk
import os
from tkinter import filedialog
import numpy as np
import math


class MultimediaTool:
    def __init__(self, master):
        self.image_src = None #immagine
        self.video_src = None #video
        self.opened = False     #booleano per verificare se il file è stato aperto
        self.aspect_r = {'W':1, 'H':1}
        self.frame = None
        self.alpha = 60 #field of view
        self.hor = 0
        self.ver = 0
        self.H = 400  #dimensioni immagine planare
        self.W = 400
        self.paused= False

        #Creiamo il menu di navigazione tramite tkinter
        self.master = master
        self.master.title("360° Multimedia Tool")   
        #imposto l'icona della finestra in modo compatibile con PyInstaller e la nuova struttura cartelle
        try:
            import sys
            base_path = sys._MEIPASS
        except Exception:
            # Se eseguito come script normale (es: da root directory `python src/multimedia_tool.py`)
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        icon_path = os.path.join(base_path, 'assets', '360icon.ico')
        try:
            self.master.iconbitmap(icon_path)
        except Exception:
            pass
        #imposto dimensione iniziale
        self.master.geometry("400x400") 
        # Crea una barra del menu
        menubar = tk.Menu(self.master)
        self.master.config(menu=menubar)
        # Creo tasti menu di navigazione
        file_menu = tk.Menu(menubar, tearoff=False) #genero le voci per il menu di navigazione, tearoff gestisce se il menu si puo staccare
        aspect_r_menu = tk.Menu(menubar, tearoff=False)
        dim_menu = tk.Menu(menubar, tearoff=False)
        # Menu File
        menubar.add_cascade(label="File", menu=file_menu) # il parametro menu indica quale menu mostrare quando si clicca sul tasto interessato
        file_menu.add_command(label="Apri", command=self.open_file)
        file_menu.add_separator()
        file_menu.add_command(label="Esci", command=self.master.quit)
        # Menu Aspect Ratio
        menubar.add_cascade(label="Aspect Ratio", menu=aspect_r_menu)
        aspect_r_menu.add_command(label="1:1", command= lambda: self.change_aspect_r(1,1))
        aspect_r_menu.add_command(label="4:3", command= lambda: self.change_aspect_r(4,3))
        aspect_r_menu.add_command(label="16:9", command= lambda: self.change_aspect_r(16,9))
        # Menu Dimensioni
        menubar.add_cascade(label="Dimensioni", menu=dim_menu)
        dim_menu.add_command(label="Altezza in px", state="disabled")
        dim_menu.add_separator()
        dim_menu.add_command(label="200", command= lambda: self.change_dim(200))
        dim_menu.add_command(label="400", command= lambda: self.change_dim(400))
        dim_menu.add_command(label="600", command= lambda: self.change_dim(600))
        dim_menu.add_command(label="800", command= lambda: self.change_dim(800))
        
        # Creo un'etichetta per visualizzare il contenuto multimediale (immagine o video)
        self.canvas = tk.Canvas(self.master, width=self.W, height=self.H)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Aggiungo la funzione di chiusura dell'applicazione
        self.master.protocol("WM_DELETE_WINDOW", self.master.quit)
        
    def open_file(self):
        # Così apro una finestra di dialogo per selezionare un file
        root = tk.Tk()
        root.withdraw() # Nasconde la finestra principale di Tkinter

        # Finestra di dialogo per la selezione del file
        file_path = filedialog.askopenfilename()
        directory_corrente = os.getcwd()
        filepath = os.path.relpath(file_path, directory_corrente)   # prendo il percorso relativo

        # Carico il file multimediale selezionato utilizzando OpenCV
        if filepath:
            if filepath.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                self.image_src = cv2.imread(filepath)
                self.video_src = None 
                self.alpha = 60     # resetto i valori a default ad ogni apertura di file
                self.hor = 0
                self.ver = 0
                self.master.bind('<Key>', self.move)  # Aggiunge la funzione di gestione dell'input da tastiera
                self.opened = True
                self.show_image(self.image_src)
            elif filepath.lower().endswith(('.mp4', '.avi', '.mkv', '.mov')):
                self.image_src = None
                self.video_src= cv2.VideoCapture(filepath, cv2.CAP_FFMPEG) #Utilizzo il codec H.264 per ottimizzare la fluidità del video.
                self.alpha = 60
                self.hor = 0
                self.ver = 0
                self.master.bind('<Key>', self.move)
                self.opened = True
                self.show_video()
            else:
                print("Formato non supportato")
    
    def change_aspect_r(self, W, H):    #funzione che gestisce la modifica dell'aspect ratio
        if self.opened == True:
            self.aspect_r['W'] = W
            self.aspect_r['H'] = H
            self.W = int(self.H * W/H)
            self.master.geometry(f"{self.W}x{self.H}")  #geometry gestisce la dimensione della finestra
            if self.aspect_r['W'] == 16:
                self.alpha = 50     
            else:
                self.alpha = 60
            self.show_image(self.image_src)

    def change_dim(self, dim):  #funzione che gestisce la modifica delle dimensioni della finestra
        if self.opened == True:
            self.H = dim
            self.W = int(self.H * self.aspect_r['W']/self.aspect_r['H'])
            self.master.geometry(f"{self.W}x{self.H}")
            self.show_image(self.image_src)
    
    def show_image(self, frame): #Funzione che richiamo per mostrare un immagine    #ALT: il motivo per cui usiamo frame (e non self.image_src) è perchè con questa funzione mostriamo anche il frame singolo del video quando lo stoppiamo
        He = frame.shape[0]  # dimensione immagine equirettangolare
        We = frame.shape[1]-1   # -1 per eliminare la striscia di pixel nera

        # Converte l'immagine in formato RGB e poi in un oggetto Tkinter PhotoImage
        planar = self.navigate(frame, self.alpha, self.hor, self.ver, He,We)
        image_rgb = cv2.cvtColor(planar, cv2.COLOR_BGR2RGB)
        image_pil = Image.fromarray(image_rgb)
        image_tk = ImageTk.PhotoImage(image_pil)
        
        # Visualizza l'immagine nella finestra Tkinter
        self.canvas.create_image(0,0, anchor=tk.NW, image=image_tk)
        self.canvas.image = image_tk

    def show_video(self):
        # Ottengo altezza e larghezza dei frame del video
        He, We = self.video_src.get(cv2.CAP_PROP_FRAME_HEIGHT), self.video_src.get(cv2.CAP_PROP_FRAME_WIDTH)-1
        # Verifico se il video è stato aperto correttamente
        if not self.video_src.isOpened():
            raise IOError("Video non trovato o non può essere aperto")
        self.update_video(He, We)

    def update_video(self, He, We):     #funzione che gestisce l'aggiornamento frame per frame del video
        if not self.paused:  # Controlla se il video non è in pausa
            ret, self.frame = self.video_src.read()     #ret True allora il frame è stato letto correttamente
            
            if ret:
                planar = self.navigate(self.frame, self.alpha, self.hor, self.ver, He, We)
                frame_rgb = cv2.cvtColor(planar, cv2.COLOR_BGR2RGB)
                frame_pil = Image.fromarray(frame_rgb)
                frame_tk = ImageTk.PhotoImage(frame_pil)
                self.canvas.delete("all")  # Rimuovi l'immagine precedente
                self.canvas.create_image(0, 0, anchor=tk.NW, image=frame_tk)
                self.canvas.image = frame_tk
            else:
                self.restart_video()
        else:        #questo caso permette di navigare il singolo frame una volta stoppato il video
            planar = self.navigate(self.frame, self.alpha, self.hor, self.ver, He, We)
            frame_rgb = cv2.cvtColor(planar, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb)
            frame_tk = ImageTk.PhotoImage(frame_pil)
            self.canvas.delete("all")  # Rimuovi l'immagine precedente
            self.canvas.create_image(0, 0, anchor=tk.NW, image=frame_tk)
            self.canvas.image = frame_tk
        #aggiornamento del frame ogni 1 millisecondo
        self.master.after(1, self.update_video, He, We)
        
    def navigate(self, equirett, fov, horRot, verRot, He, We):           #Funzione dove viene effettuato l'inverse-mapping.
        alpha_h = math.radians(fov * self.aspect_r['W']/self.aspect_r['H'])     #fov orizzontale (dipende dall'aspect ratio)
        alpha_v = math.radians(fov)                                            #fov verticale
        #Trasformiamo in radianti
        horRot = math.radians(horRot)   #variabile che gestisce l'angolo di rotazione orizzontale
        verRot = math.radians(verRot)

        v = np.linspace(-math.tan(alpha_v/2), math.tan(alpha_v/2), self.H)   
        u = np.linspace(-math.tan(alpha_h/2),math.tan(alpha_h/2), self.W)

        y, z = np.meshgrid(u, v)        #genero griglia pixel
        z = -z.copy()                   #ribalto asse z
        x = np.ones_like(y)             #genero vettore delle x a 1

        Pi = np.stack([x, y, z], axis=-1)   #genero matrice dei pixel con coordinate 3d, lungo l'immagine planarare

        Rz = np.array([[math.cos(horRot), -math.sin(horRot), 0], [math.sin(horRot), math.cos(horRot), 0], [0, 0, 1]])
        Ry = np.array([[math.cos(verRot), 0, math.sin(verRot)], [0, 1, 0], [-math.sin(verRot), 0, math.cos(verRot)]])
        Ry = np.transpose(Ry)   #inverto senso di rotazione per y

        R = np.dot(Ry, Rz)          #genero matrice di rotazione

        rotated_points = np.dot(Pi, R)      # ottengo coordinate ruotate

        # Normalizzo i punti
        norms = np.linalg.norm(rotated_points, axis=-1, keepdims=True)  #calcolo norma di ogni punto della matrice
        Ps = rotated_points / norms                                     #ottengo punti sulla superficie sferica

        phi = np.arctan2(Ps[..., 1], Ps[..., 0])                #calcolo coordinate sferiche
        theta = np.arccos(Ps[..., 2])

        xe = ((phi / math.pi) + 1) * We / 2                 #calcolo coordinate nell' equirettangolare  (secondo me phi varia da -pi a +pi)
        ye = He / (math.pi) * theta                         # forse theta varia da 0 a pi

        map1 = xe               # Mappe di trasformazione per l'interpolazione bilineare
        map2 = ye
        #restituisco immagine planare
        return cv2.remap(equirett, map1.astype(np.float32), map2.astype(np.float32), interpolation=cv2.INTER_LINEAR)
            #map1 e map2 rappresenta la coordinata (x, y) del pixel dell'immagine di input che verrà mappato alla posizione del pixel corrispondente nell'immagine di output.
    
    def start_stop_video(self):     #funzione che imposta pausa o play
        self.paused = not self.paused

    def restart_video(self):        # Riavvia il video
        self.video_src.set(cv2.CAP_PROP_POS_FRAMES, 0)  
        self.paused = False

    def move(self, event):      # funzione che gestisce input da tastiera
        key = event.char
        if key == 'w':
            self.ver += -5
        elif key == 's':
            self.ver += 5
        elif key == 'a':
            self.hor += 5
        elif key == 'd':
            self.hor += -5
        elif key == '+':
            self.alpha = max(20, self.alpha - 5)    #fov al minimo pari a 20° 
        elif key == '-':
            if self.aspect_r['W'] == 1:
                self.alpha = min(85, self.alpha + 5)
            elif self.aspect_r['W'] == 4:
                self.alpha = min(65, self.alpha + 5)
            elif self.aspect_r['W'] == 16:
                self.alpha = min(50, self.alpha + 5)
        elif key == ' ':  # Spazio per avviare/fermare il video
            self.start_stop_video()
        elif key == 'r':  # R per riavviare il video
            self.restart_video()
        elif key == '\x1b':  # ESC key
            self.master.quit
        if self.image_src is not None:      #adesso aggiorno la visualizzazione dopo le modifiche
            self.show_image(self.image_src)
        elif self.paused:  #questo caso permette di navigare il singolo frame una volta stoppato il video
            self.show_image(self.frame)
    

def main():
    root = tk.Tk()
    app = MultimediaTool(root)
    root.mainloop()
        
if __name__ == "__main__":
    main()