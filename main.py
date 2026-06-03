# v11. adjust colors

import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import cv2
import numpy as np

BG_MAIN = "#DCE6F1" #"#EAEAEA"     # light grey

BG_PANEL =  "#808080" #"#FFFFFF"    # white "#EDF2FA"
BORDER = "#B0BEC5"

TEXT = "#333333"        # dark text
ACCENT = "#4A90E2"      # blue

# Buttons
BTN_SELECT = "#3A6EA5"
BTN_SELECT_HOVER = "#2F5A87"
TEXT_BTN = "#FFFFFF"


BTN_SELECT = "#3A6EA5"
BTN_SELECT_HOVER = "#2F5A87"
BTN_PROCESS = "#4CAF50"
    
BTN_PROCESS_HOVER = "#3E8E41"

BTN_RESTART = "#E57373"
BTN_RESTART_HOVER = "#D65C5C"
TEXT_BTN = "white"




class ImageCompareGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Comparison Tool")
        self.root.geometry("1000x800")
        
        self.content = tk.Frame(self.root, bg=BG_MAIN)
        self.content.pack(fill="both", expand=False)
        self.root.configure(bg=BG_MAIN)

        self.img1 = None
        self.img2 = None

        self._resize_job = None  # for resize control

        
        # Force Tkinter to update layout first
        self.root.update_idletasks()

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        window_width = int(screen_width * 0.5)
        window_height = int(screen_height * 0.8)
        
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2 - int(screen_height * 0.05)
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.create_buttons()
        self.setup_layout()

    # ---------- Buttons ----------
    def create_buttons(self):
        frame = tk.Frame(self.root)
        frame.pack(side="top", pady=10)

            
        # -------- Load Image 1 --------
        btn1 = tk.Button(
            frame,
            text="Load Image 1",
            command=self.load_img1,
            bg=BTN_SELECT,
            fg=TEXT_BTN,
            activebackground=BTN_SELECT_HOVER,
            relief="flat",          # ✅ removes border
            padx=12,
            pady=6,
            font=("Arial", 9, "bold")
        )
        btn1.grid(row=0, column=0, padx=8)

        #tk.Button(frame, text="Load Image 2", command=self.load_img2).grid(row=0, column=1, padx=5)
        
        #-------- Load Image 2 --------
        btn2 = tk.Button(
            frame,
            text="Load Image 2",
            command=self.load_img2,
            bg=BTN_SELECT,
            fg=TEXT_BTN,
            activebackground=BTN_SELECT_HOVER,
            relief="flat",
            padx=12, 
            pady=6,
            font=("Arial", 9, "bold")
        )
        btn2.grid(row=0, column=1, padx=8)

        # -------- Process --------        
        self.btn_process = tk.Button(
            frame,
            text="Process",
            command=self.process,
            state=tk.DISABLED,
            bg=BTN_PROCESS,
            fg=TEXT_BTN,
            activebackground=BTN_PROCESS_HOVER,
            relief="flat",
            padx=12,
            pady=6,
            font=("Arial", 9, "bold")
        )
        self.btn_process.grid(row=0, column=2, padx=8)

        
        # -------- Restart --------
        self.btn_restart = tk.Button(
            frame,
            text="Restart",
            command=self.restart,
            bg=BTN_RESTART,
            fg=TEXT_BTN,
            activebackground=BTN_RESTART_HOVER,
            relief="flat",
            padx=12,
            pady=6,
            font=("Arial", 9, "bold")
        )
        #self.btn_restart.grid(row=0, column=3, padx=8)




        #self.btn_process = tk.Button(frame, text="Process", command=self.process, state=tk.DISABLED)
        #self.btn_process.grid(row=0, column=2, padx=5)

        #self.btn_restart = tk.Button(frame, text="Restart", command=self.restart)

    # ---------- Layout ----------
    def setup_layout(self):

        self.content = tk.Frame(self.root)
        self.content.pack(fill="both", expand=True)

        # 3 equal rows
        for i in range(2):
            self.content.rowconfigure(i, weight=1)

        for j in range(2):
            self.content.columnconfigure(j, weight=1)

        # Labels
        self.label_img1 = tk.Label(self.content, bg=BG_PANEL, relief="flat", borderwidth=1)
        self.label_img2 = tk.Label(self.content, bg=BG_PANEL, relief="flat", borderwidth=1)
        self.label_diff = tk.Label(self.content, bg=BG_PANEL, relief="flat", borderwidth=1)
        self.label_result = tk.Label(self.content, bg=BG_PANEL, relief="flat", borderwidth=1)

        self.label_img1.grid(row=0, column=0, sticky="nsew")
        self.label_img2.grid(row=0, column=1, sticky="nsew")
        self.label_diff.grid(row=1, column=0, columnspan=1, sticky="nsew")
        self.label_result.grid(row=1, column=1, columnspan=1, sticky="nsew")

        self.labels = [
            self.label_img1,
            self.label_img2,
            self.label_diff,
            self.label_result
        ]

        self.root.bind("<Configure>", self.on_resize)

    # ---------- Image Loading ----------
    def load_img1(self):
        path = filedialog.askopenfilename()
        if path:
            self.img1 = cv2.imread(path)
            self.display_image(self.img1, self.label_img1, "First Image")
            self.check_ready()

    def load_img2(self):
        path = filedialog.askopenfilename()
        if path:
            self.img2 = cv2.imread(path)
            self.display_image(self.img2, self.label_img2, "Second Image")
            self.check_ready()

    def check_ready(self):
        if self.img1 is not None and self.img2 is not None:
            self.btn_process.config(state=tk.NORMAL)

    # ---------- Processing ----------
    def process(self):
        img1 = self.img1.copy()
        img2 = self.img2.copy()

        gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

        orb = cv2.ORB_create(5000)
        kp1, des1 = orb.detectAndCompute(gray1, None)
        kp2, des2 = orb.detectAndCompute(gray2, None)

        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(des1, des2)
        matches = sorted(matches, key=lambda x: x.distance)
        good_matches = matches[:300]

        pts1 = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1,1,2)
        pts2 = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1,1,2)

        H, _ = cv2.findHomography(pts2, pts1, cv2.RANSAC, 5.0)
        aligned2 = cv2.warpPerspective(img2, H, (img1.shape[1], img1.shape[0]))

        diff = cv2.absdiff(img1, aligned2)
        diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(diff_gray, 30, 255, cv2.THRESH_BINARY)

        output = img1.copy()
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if w * h > 100:
                cv2.rectangle(output, (x,y), (x+w, y+h), (0,0,255), 2)

        self.diff_img = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
        self.result_img = output

        self.display_image(self.diff_img, self.label_diff, "Difference between Images")
        self.display_image(self.result_img, self.label_result, "Boxed Differences")

        self.btn_restart.grid(row=0, column=3, padx=5)

    # ---------- Display ----------
    def display_image(self, img, label, title=""):
        label.original = img
        label.title = title
        self.update_label_image(label)

    def update_label_image(self, label):
        if not hasattr(label, 'original'):
            return

        img = label.original
        h, w = img.shape[:2]

        label_w = label.winfo_width()
        label_h = label.winfo_height()

        # ✅ Critical stability check
        if label_w < 50 or label_h < 50:
            return

        # ✅ Prevent over-expansion bug
        max_allowed_h = self.root.winfo_height() // 3
        if label_h > max_allowed_h:
            label_h = max_allowed_h

        scale = min(label_w / w, label_h / h)
        new_size = (int(w * scale), int(h * scale))

        resized = cv2.resize(img, new_size)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        im = ImageTk.PhotoImage(Image.fromarray(rgb))

        label.image = im
        #label.config(image=im)
        
        if hasattr(label, "title"):
            label.config(image=im, text=label.title, compound="bottom", fg="white", font=("Arial", 12, "bold"))
        else:
            label.config(image=im)


    # ---------- Resize (Debounced) ----------
    def on_resize(self, event):
        if self._resize_job:
            self.root.after_cancel(self._resize_job)

        self._resize_job = self.root.after(100, self.resize_images)

    def resize_images(self):
        for lbl in self.labels:
            self.update_label_image(lbl)

    # ---------- Restart ----------
    def restart(self):
        
        for lbl in self.labels:
            lbl.config(image="", text="")   # ✅ clear image AND text
            if hasattr(lbl, 'original'):
                del lbl.original
                
            if hasattr(lbl, 'title'):       # ✅ remove stored title
                del lbl.title


        self.img1 = None
        self.img2 = None
        self.btn_process.config(state=tk.DISABLED)
        self.btn_restart.grid_forget()

# ---------- Run ----------
root = tk.Tk()
app = ImageCompareGUI(root)
root.mainloop()