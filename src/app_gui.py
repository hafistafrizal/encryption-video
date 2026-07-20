"""
Simplified Modern GUI for File Encryption/Decryption.
Uses CustomTkinter TabView for cleaner code and interface.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import sys
import threading
import queue
from ctypes import windll
from cipher_logic import enkripsi_file, dekripsi_file

# Theme Setup
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def resource_path(relative_path):
    """ Dapatkan path absolut ke resource, baik untuk dev maupun untuk PyInstaller """
    try:
        # PyInstaller membuat folder temp dan menyimpannya di _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

class CryptoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- KONFIGURASI WINDOW & ICON (PERBAIKAN DI SINI) ---
        self.title("Endes Video")
        self.geometry("700x600")

        # 1. Trik agar Icon Taskbar Windows berubah 
        try:
            myappid = 'endes.video.app.v1'
            windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except Exception:
            pass 

        # 2. Pasang Icon Aplikasi
        try:
            # Pastikan nama file icon benar ("enk.ico" atau "logo.ico")
            icon_path = resource_path("enk.ico") 
            self.iconbitmap(icon_path) 
        except Exception:
            print("Icon tidak ditemukan, menggunakan default.")

        # --- DATA & QUEUE ---
        self.file_path = ctk.StringVar()
        self.status = ctk.StringVar(value="Ready")
        self.queue = queue.Queue()
        self.progress_queue = queue.Queue()
        self.target_progress = 0.0

        # --- LAYOUT UTAMA ---
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.enc_tab = self.tabview.add("Enkripsi")
        self.dec_tab = self.tabview.add("Dekripsi")
        
        # Build UI for both tabs
        self.build_tab(self.enc_tab, mode="Enkripsi")
        self.build_tab(self.dec_tab, mode="Dekripsi")

        # Shared Log Area (Bottom)
        self.log_box = ctk.CTkTextbox(self, height=120, font=("Consolas", 11))
        self.log_box.pack(fill="x", padx=20, pady=(0, 20))
        self.log_box.insert("0.0", "--- System Ready ---\n")
        self.log_box.configure(state="disabled")

        # Start periodic updates
        self.check_queues()

    def toggle_visibility(self, entry, state_var):
        if state_var.get():
            entry.configure(show="*")
            state_var.set(False)
        else:
            entry.configure(show="")
            state_var.set(True)

    def build_tab(self, parent, mode):
        """Generates the UI elements for a tab."""
        parent.grid_columnconfigure(0, weight=1)

        # 1. File Selection
        ctk.CTkLabel(parent, text="Select File:", font=("Arial", 14, "bold")).grid(row=0, column=0, sticky="w", pady=(15,5))
        
        file_frame = ctk.CTkFrame(parent, fg_color="transparent")
        file_frame.grid(row=1, column=0, sticky="ew")
        
        entry = ctk.CTkEntry(file_frame, textvariable=self.file_path, placeholder_text="Path to file...")
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(file_frame, text="Browse", width=80, command=self.browse_file).pack(side="right")

        # 2. Key Inputs
        ctk.CTkLabel(parent, text="Vigenère Key:", font=("Arial", 12, "bold")).grid(row=2, column=0, sticky="w", pady=(15,5))
        v_frame = ctk.CTkFrame(parent, fg_color="transparent")
        v_frame.grid(row=3, column=0, sticky="ew")
        v_frame.grid_columnconfigure(0, weight=1)

        v_entry = ctk.CTkEntry(v_frame, show="*")
        v_entry.grid(row=0, column=0, sticky="ew")

        v_visible = ctk.BooleanVar(value=False)
        ctk.CTkButton(
            v_frame, text="👁", width=40,
            command=lambda: self.toggle_visibility(v_entry, v_visible)
        ).grid(row=0, column=1, padx=(5, 0))

        ctk.CTkLabel(parent, text="Transposition Key:", font=("Arial", 12, "bold")).grid(row=4, column=0, sticky="w", pady=(15,5))
        t_frame = ctk.CTkFrame(parent, fg_color="transparent")
        t_frame.grid(row=5, column=0, sticky="ew")
        t_frame.grid_columnconfigure(0, weight=1)

        t_entry = ctk.CTkEntry(t_frame, show="*")
        t_entry.grid(row=0, column=0, sticky="ew")

        t_visible = ctk.BooleanVar(value=False)
        ctk.CTkButton(
            t_frame, text="👁", width=40,
            command=lambda: self.toggle_visibility(t_entry, t_visible)
        ).grid(row=0, column=1, padx=(5, 0))

        # 3. Mode Specifics
        rows_entry = None
        if mode == "Enkripsi":
            ctk.CTkLabel(parent, text="Block Rows (Advance):", font=("Arial", 12)).grid(row=6, column=0, sticky="w", pady=(10,5))
            rows_entry = ctk.CTkEntry(parent, placeholder_text="1024")
            rows_entry.insert(0, "1024")
            rows_entry.grid(row=7, column=0, sticky="ew")

        # 4. Action Button & Progress
        btn_text = f"RUN ENCRYPTION" if mode == "Enkripsi" else f"RUN DECRYPTION"
        color = "#2CC985" if mode == "Enkripsi" else "#3B8ED0"
        
        # Wrapper to capture widgets
        action = lambda: self.start_process(mode, v_entry.get(), t_entry.get(), rows_entry.get() if rows_entry else "1024")
        
        ctk.CTkButton(parent, text=btn_text, fg_color=color, height=40, font=("Arial", 14, "bold"), 
                      command=action).grid(row=8, column=0, sticky="ew", pady=25)

        self.progress_bar = ctk.CTkProgressBar(parent)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=9, column=0, sticky="ew")

    def browse_file(self):
        video_types = [("Video Files", "*.mp4 *.mkv *.avi *.mov *.wmv *.flv"), ("All Files", "*.*")]
        f = filedialog.askopenfilename(filetypes=video_types)
        if f: self.file_path.set(f)

    def log(self, msg):
        self.queue.put(msg)

    def check_queues(self):
        # Log Queue
        while not self.queue.empty():
            msg = self.queue.get()
            self.log_box.configure(state="normal")
            self.log_box.insert("end", f"> {msg}\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        
        # Progress Queue
        while not self.progress_queue.empty():
            self.target_progress = self.progress_queue.get()
            
        # Smooth Animation
        current = self.progress_bar.get()
        if current < self.target_progress:
            step = (self.target_progress - current) * 0.1
            if step < 0.0005: step = 0.0005
            new_val = min(current + step, self.target_progress)
            self.progress_bar.set(new_val)
        elif current > self.target_progress and self.target_progress == 0: 
            self.progress_bar.set(0)
            
        self.after(20, self.check_queues)

    def start_process(self, mode, vkey, tkey, rows):
        infile = self.file_path.get()
        if not infile or not vkey or not tkey:
            messagebox.showerror("Error", "All fields are required!")
            return

        base, ext = os.path.splitext(infile)
        video_types = [("Video Files", "*.mp4 *.mkv *.avi *.mov *.wmv *.flv")]
        
        if mode == "Enkripsi":
            initial = f"{base}_secure{ext}"
        else:
            initial = f"{base}_restored{ext}"
            
        outfile = filedialog.asksaveasfilename(initialfile=initial, filetypes=video_types, defaultextension=ext)
        if not outfile: return
        
        self.log(f"Starting {mode}...")
        self.progress_bar.set(0)
        self.target_progress = 0.0

        def work():
            try:
                cb = lambda p, s: self.progress_queue.put(p/100)
                r = int(rows) if rows.isdigit() else 1024
                
                if mode == "Enkripsi":
                    enkripsi_file(infile, outfile, vkey, tkey, baris=r, progress_callback=cb)
                else:
                    dekripsi_file(infile, outfile, vkey, tkey, progress_callback=cb)
                
                self.log(f"{mode} Finished Successfully!")
                self.progress_queue.put(1.0)
                messagebox.showinfo("Success", "Done!")
            except Exception as e:
                self.log(f"Error: {e}")
                messagebox.showerror("Error", str(e))

        threading.Thread(target=work, daemon=True).start()

if __name__ == "__main__":
    app = CryptoApp()
    app.mainloop()