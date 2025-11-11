import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import subprocess
import threading
import os

class GobusterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Gobuster GUI - Directory Buster")
        self.root.geometry("720x620")
        self.root.configure(padx=12, pady=12)

        self.process = None
        self.create_widgets()

    # --------------------------------------------------------------
    def create_widgets(self):
        # ---- Target URL ------------------------------------------------
        ttk.Label(self.root, text="Target URL:").grid(row=0, column=0, sticky="w", pady=4)
        self.url_var = tk.StringVar(value="http://example.com")
        ttk.Entry(self.root, textvariable=self.url_var, width=60).grid(row=0, column=1, columnspan=2, sticky="we", pady=4)

        # ---- Wordlist --------------------------------------------------
        ttk.Label(self.root, text="Wordlist:").grid(row=1, column=0, sticky="w", pady=4)
        self.wordlist_var = tk.StringVar()
        ttk.Entry(self.root, textvariable=self.wordlist_var, width=50).grid(row=1, column=1, sticky="we", pady=4)
        ttk.Button(self.root, text="Browse", command=self.browse_wordlist).grid(row=1, column=2, padx=5)

        # ---- Extensions ------------------------------------------------
        ttk.Label(self.root, text="Extensions (comma-separated):").grid(row=2, column=0, sticky="w", pady=4)
        self.ext_var = tk.StringVar(value="php,html,txt")
        ttk.Entry(self.root, textvariable=self.ext_var, width=50).grid(row=2, column=1, columnspan=2, sticky="we", pady=4)

        # ---- Status codes (positive) -----------------------------------
        ttk.Label(self.root, text="Status codes to show:").grid(row=3, column=0, sticky="w", pady=4)
        self.codes_var = tk.StringVar(value="200,204,301,302,307,401,403")
        ttk.Entry(self.root, textvariable=self.codes_var, width=50).grid(row=3, column=1, columnspan=2, sticky="we", pady=4)

        # ---- Threads ---------------------------------------------------
        ttk.Label(self.root, text="Threads:").grid(row=4, column=0, sticky="w", pady=4)
        self.threads_var = tk.StringVar(value="50")
        ttk.Entry(self.root, textvariable=self.threads_var, width=10).grid(row=4, column=1, sticky="w")

        # ---- Buttons ---------------------------------------------------
        btn_frame = ttk.Frame(self.root)
        btn_frame.grid(row=5, column=0, columnspan=3, pady=12)
        self.run_btn = ttk.Button(btn_frame, text="Run Gobuster", command=self.start_gobuster)
        self.run_btn.pack(side="left", padx=5)
        self.stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop_gobuster, state="disabled")
        self.stop_btn.pack(side="left", padx=5)

        # ---- Output ----------------------------------------------------
        ttk.Label(self.root, text="Output:").grid(row=6, column=0, sticky="nw", pady=(12,4))
        self.output = scrolledtext.ScrolledText(
            self.root, height=22, state="disabled",
            bg="#1e1e1e", fg="#00ff00", font=("Consolas", 10)
        )
        self.output.grid(row=7, column=0, columnspan=3, sticky="nsew", pady=4)

        # Grid weights
        self.root.rowconfigure(7, weight=1)
        self.root.columnconfigure(1, weight=1)

    # --------------------------------------------------------------
    def browse_wordlist(self):
        path = filedialog.askopenfilename(
            title="Select Wordlist",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if path:
            self.wordlist_var.set(path)

    # --------------------------------------------------------------
    def start_gobuster(self):
        url = self.url_var.get().strip()
        wordlist = self.wordlist_var.get().strip()

        if not url.lower().startswith(("http://", "https://")):
            messagebox.showerror("Error", "URL must start with http:// or https://")
            return
        if not os.path.isfile(wordlist):
            messagebox.showerror("Error", f"Wordlist not found:\n{wordlist}")
            return

        # Build command
        cmd = [
            "gobuster", "dir",
            "-u", url,
            "-w", wordlist,
            "-t", self.threads_var.get().strip()
        ]

        # Extensions
        exts = self.ext_var.get().strip()
        if exts:
            cmd += ["-x", exts.replace(" ", "")]

        # Positive status codes
        codes = self.codes_var.get().strip()
        if codes:
            cmd += ["-s", codes.replace(" ", "")]

        # OPTIONAL: blacklist 404 (default) – you can uncomment if you want to be explicit
        # cmd += ["-b", "404"]

        # Run in a background thread
        self.run_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.clear_output()
        self.append_output(f"Running: {' '.join(cmd)}\n\n")

        threading.Thread(target=self.run_command, args=(cmd,), daemon=True).start()

    # --------------------------------------------------------------
    def run_command(self, cmd):
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )

            for line in self.process.stdout:
                if line.strip():
                    self.append_output(line)
            self.process.wait()
        except Exception as e:
            self.append_output(f"\n[ERROR] {e}\n")
        finally:
            self.append_output("\n=== Gobuster finished ===\n")
            self.reset_buttons()

    # --------------------------------------------------------------
    def stop_gobuster(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.append_output("\n[STOPPED by user]\n")
        self.reset_buttons()

    # --------------------------------------------------------------
    def reset_buttons(self):
        self.run_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.process = None

    # --------------------------------------------------------------
    def clear_output(self):
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.config(state="disabled")

    # --------------------------------------------------------------
    def append_output(self, text):
        self.output.config(state="normal")
        self.output.insert(tk.END, text)
        self.output.see(tk.END)
        self.output.config(state="disabled")
        self.root.update_idletasks()


if __name__ == "__main__":
    root = tk.Tk()
    GobusterGUI(root)
    root.mainloop()