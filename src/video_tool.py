import cv2
import numpy as np
import math
import tkinter as tk
from tkinter import filedialog
import os

def calculate_Pi(fov, H, W):
    alpha = math.radians(fov)
    v = np.linspace(-math.tan(alpha/2), math.tan(alpha/2), H)
    u = np.linspace(-math.tan(alpha/2), math.tan(alpha/2), W)
    y, z = np.meshgrid(u, v)
    z = -z.copy()
    x = np.ones_like(y)
    Pi = np.stack([x, y, z], axis=-1)
    return Pi

def calculate_rotation_matrices(hor, ver):
    horRot, verRot = math.radians(hor), math.radians(ver)
    Rz = np.array([[math.cos(horRot), -math.sin(horRot), 0], [math.sin(horRot), math.cos(horRot), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(verRot), 0, math.sin(verRot)], [0, 1, 0], [-math.sin(verRot), 0, math.cos(verRot)]])
    Ry = np.transpose(Ry)
    R = np.dot(Ry, Rz)
    return R

def navigate(frame, Pi, R, We, H):
    rotated_points = np.dot(Pi, R)
    norms = np.linalg.norm(rotated_points, axis=-1, keepdims=True)
    Ps = rotated_points / norms
    phi = np.arctan2(Ps[..., 1], Ps[..., 0])
    theta = np.arccos(Ps[..., 2])
    xe = ((phi / math.pi) + 1) * We / 2
    ye = He / math.pi * theta
    map1 = xe
    map2 = ye
    planar = cv2.remap(frame, map1.astype(np.float32), map2.astype(np.float32), interpolation=cv2.INTER_LINEAR)
    return planar

def start_stop_video():
    global paused
    paused = not paused

def restart_video():
    global video
    video.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Riavvia il video
    global paused
    paused = False  # Assicura che il video venga riprodotto

def move(key):
    global ver, hor, alpha, Pi, H, W, video, paused
    if key == ord('w'):
        ver += -5
    elif key == ord('s') :
        ver += 5
    elif key == ord('a'):
        hor += 5
    elif key == ord('d'):
        hor += -5
    elif key == ord('+'):
        alpha = max(10, alpha - 10)
        Pi = calculate_Pi(alpha, H, W)
    elif key == ord('-'):
        alpha = min(90, alpha + 10)
        Pi = calculate_Pi(alpha, H, W)
    elif key == ord(' '):  # Spazio per avviare/fermare il video
        start_stop_video()
    elif key == ord('r'):  # R per riavviare il video
        restart_video()

if __name__ == "__main__":
    # Apro una finestra di dialogo per selezionare un file
    root = tk.Tk()
    root.withdraw()  # Nasconde la finestra principale di Tkinter

    # Finestra di dialogo per la selezione del file
    file_path = filedialog.askopenfilename()
    directory_corrente = os.getcwd()
    filepath = os.path.relpath(file_path, directory_corrente)
    video = cv2.VideoCapture(filepath, cv2.CAP_FFMPEG)
    alpha = 60
    hor = 0
    ver = 0
    H, W = 400, 400 
    He, We = video.get(cv2.CAP_PROP_FRAME_HEIGHT), video.get(cv2.CAP_PROP_FRAME_WIDTH)-1
    Pi = calculate_Pi(alpha, H, W)
    paused = False

    if video is None or not video.isOpened():
        raise IOError("video not found")
    else:
        while True:
            if not paused:
                ret, frame = video.read()
                if not ret:
                    break
            R = calculate_rotation_matrices(hor, ver)
            planar = navigate(frame, Pi, R, We, H)
            cv2.imshow('Planar video', planar)

            key = cv2.waitKey(1) & 0xFF
            if key == 27 or cv2.getWindowProperty('Planar video', cv2.WND_PROP_VISIBLE) < 1:  # Tasto ESC o chiusura finestra
                break
            else:
                move(key)

    video.release()
    cv2.destroyAllWindows()
