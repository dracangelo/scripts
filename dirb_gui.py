import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import subprocess
import threading
import os

class DirbGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Dirb GUI - Web Content Scanner")
        self.root.geometry("780x700")
        self.root.configure(padx=12, pady=12)

        self.process = None
        self.create_widgets()

    def create_widgets(self):
        # === Target URL ===
        ttk.Label(self.root, text="Target URL:").grid(row=0, column=0, sticky="w", pady=4)
        self.url_var = tk.StringVar(value="https://example.com")
        ttk.Entry(self.root, textvariable=self.url_var, width=62).grid(row=0, column=1, columnspan=2, sticky="we", pady=4)

        # === Wordlist ===
        ttk.Label(self.root, text="Wordlist:").grid(row=1, column=0, sticky="w", pady=4)
        self.wordlist_var = tk.StringVar(value="/usr/share/wordlists/dirb/common.txt")
        ttk.Entry(self.root, textvariable=self.wordlist_var, width=52).grid(row=1, column=1, sticky="we", pady=4)
        ttk.Button(self.root, text="Browse", command=self.browse_wordlist).grid(row=1, column=2, padx=5)

        # === Extensions ===
        ttk.Label(self.root, text="Extensions:").grid(row=2, column=0, sticky="w", pady=4)
        self.ext_var = tk.StringVar(value="php,html,txt")
        ttk.Entry(self.root, textvariable=self.ext_var, width=52).grid(row=2, column=1, columnspan=2, sticky="we", pady=4)

        # === Advanced Options Frame ===
        opt_frame = ttk.LabelFrame(self.root, text="Advanced Options")
        opt_frame.grid(row=3, column=0, columnspan=3, sticky="we", pady=10, padx=2)

        # Threads
        ttk.Label(opt_frame, text="Threads:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        self.threads_var = tk.StringVar(value="25")
        ttk.Entry(opt_frame, textvariable=self.threads_var, width=8).grid(row=0, column=1, sticky="w", padx=5)

        # Timeout
        ttk.Label(opt_frame, text="Timeout (s):").grid(row=0, column=2, sticky="w", padx=5, pady=3)
        self.timeout_var = tk.StringVar(value="10")
        ttk.Entry(opt_frame, textvariable=self.timeout_var, width=8).grid(row=0, column=3, sticky="w", padx=5)

        # HTTP Method
        ttk.Label(opt_frame, text="HTTP Method:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        self.method_var = tk.StringVar(value="GET")
        method_combo = ttk.Combobox(opt_frame, textvariable=self.method_var, values=["GET", "POST", "HEAD"], width=6)
        method_combo.grid(row=1, column=1, sticky="w", padx=5)

        # Follow Redirects
        self.follow_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opt_frame, text="Follow Redirects", variable=self.follow_var).grid(row=1, column=2, columnspan=2, sticky="w", padx=5, pady=3)

        # === Buttons ===
        btn_frame = ttk.Frame(self.root)
        btn_frame.grid(row=4, column=0, columnspan=3, pady=14)
        self.run_btn = ttk.Button(btn_frame, text="Run Dirb", command=self.start_dirb)
        self.run_btn.pack(side="left", padx=6)
        self.stop_btn = ttk.Button(btn_frame, text="Stop", command=self.stop_dirb, state="disabled")
        self.stop_btn.pack(side="left", padx=6)
        self.clear_btn = ttk.Button(btn_frame, text="Clear", command=self.clear_output)
        self.clear_btn.pack(side="left", padx=6)

        # === Output ===
        ttk.Label(self.root, text="Live Output:").grid(row=5, column=0, sticky="nw", pady=(14,4))
        self.output = scrolledtext.ScrolledText(
            self.root, height=24, state="disabled",
            bg="#0d1117", fg="#79c0ff", font=("Consolas", 10), insertbackground="white"
        )
        self.output.grid(row=6, column=0, columnspan=3, sticky="nsew", pady=4)

        # Grid weights
        self.root.rowconfigure(6, weight=1)
        self.root.columnconfigure(1, weight=1)

    def browse_wordlist(self):
        path = filedialog.askopenfilename(
            title="Select Wordlist",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if path:
            self.wordlist_var.set(path)

    def start_dirb(self):
        url = self.url_var.get().strip()
        wordlist = self.wordlist_var.get().strip()

        if not url.lower().startswith(("http://", "https://")):
            messagebox.showerror("Error", "URL must start with http:// or https://")
            return
        if not os.path.isfile(wordlist):
            messagebox.showerror("Error", f"Wordlist not found:\n{wordlist}")
            return

        # Build command
        cmd = ["dirb", url, wordlist]

        # Extensions → use -X (not -x)
        exts = self.ext_var.get().strip()
        if exts:
            cmd += ["-X", exts.replace(" ", "")]

        # Threads
        try:
            threads = int(self.threads_var.get())
            if threads > 0:
                cmd += ["-z", str(threads)]
        except:
            pass

        # Timeout
        try:
            timeout = int(self.timeout_var.get())
            if timeout > 0:
                cmd += ["-t", str(timeout)]
        except:
            pass

        # HTTP Method
        method = self.method_var.get().strip().upper()
        if method in ["GET", "POST", "HEAD"]:
            cmd += ["-H", method]

        # Follow redirects
        if self.follow_var.get():
            cmd += ["-f"]

        # Silent mode (no banner)
        cmd += ["-S"]

        # Show command
        self.clear_output()
        self.append_output(f"Running: {' '.join(cmd)}\n\n")

        # UI state
        self.run_btn.config(state="disabled")
        self.stop_btn.config(state="normal")

        # Run in background
        threading.Thread(target=self.run_command, args=(cmd,), daemon=True).start()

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
            self.append_output("\nDirb scan completed.\n")
            self.reset_buttons()

    def stop_dirb(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.append_output("\n[STOPPED by user]\n")
        self.reset_buttons()

    def reset_buttons(self):
        self.run_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.process = None

    def clear_output(self):
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.config(state="disabled")

    def append_output(self, text):
        self.output.config(state="normal")
        self.output.insert(tk.END, text)
        self.output.see(tk.END)
        self.output.config(state="disabled")
        self.root.update_idletasks()


if __name__ == "__main__":
    root = tk.Tk()
    DirbGUI(root)
    root.mainloop()