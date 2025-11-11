import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import subprocess
import threading
import os

class GobusterGUI:
    #=== GUI ===
    def __init__(self, root):
        self.root = root
        self.root.title("Gobuster GUI - Directory Buster")
        self.root.geometry("700x600") #GUI size
        self.root.configure(padx=10, pady=10)

        self.create_widgets()
        self.process = None

    #=== Widgets ===
    def create_widgets(self):
        # === Target URL ===
        ttk.Label(self.root, text="Target URL:").grid(row=0, column=0, sticky="w", pady=5) #Label for target URL
        self.url_var = tk.StringVar() #Variable for target URL
        self.url_entry = ttk.Entry(self.root, textvariable=self.url_var, width=60) #Entry for target URL
        self.url_entry.grid(row=0, column=1, columnspan=2, sticky="we", pady=5)#Grid for target URL
        self.url_entry.insert(0, "http://example.com") #Default target URL

        # === Wordlist ===
        ttk.Label(self.root, text="Wordlist:").grid(row=1, column=0, sticky="w", pady=5)#Label for wordlist
        self.wordlist_var = tk.StringVar() #Variable for wordlist
        self.wordlist_entry = ttk.Entry(self.root, textvariable=self.wordlist_var, width=50) #Entry for wordlist
        self.wordlist_entry.grid(row=1, column=1, sticky="we", pady=5) #Grid for wordlist
        ttk.Button(self.root, text="Browse", command=self.browse_wordlist).grid(row=1, column=2, padx=5) #Browse button for wordlist

        # === Extensions ===
        ttk.Label(self.root, text="Extensions (comma-separated):").grid(row=2, column=0, sticky="w", pady=5)#Label for extensions
        self.ext_var = tk.StringVar() #Variable for extensions
        self.ext_entry = ttk.Entry(self.root, textvariable=self.ext_var, width=50) #Entry for extensions
        self.ext_entry.grid(row=2, column=1, columnspan=2, sticky="we", pady=5) #Grid for extensions
        self.ext_entry.insert(0, "php,html,txt") #Default extensions

        # === Status Codes ===
        ttk.Label(self.root, text="Status Codes (e.g., 200,301):").grid(row=3, column=0, sticky="w", pady=5)#Label for status codes
        self.codes_var = tk.StringVar() #Variable for status codes
        self.codes_entry = ttk.Entry(self.root, textvariable=self.codes_var, width=50) #Entry for status codes
        self.codes_entry.grid(row=3, column=1, columnspan=2, sticky="we", pady=5) #Grid for status codes
        self.codes_entry.insert(0, "200,204,301,302,307,401,403") #Default status codes

        # === Threads ===
        ttk.Label(self.root, text="Threads:").grid(row=4, column=0, sticky="w", pady=5)
        self.threads_var = tk.StringVar(value="50")
        self.threads_entry = ttk.Entry(self.root, textvariable=self.threads_var, width=10)
        self.threads_entry.grid(row=4, column=1, sticky="w")

        # === Run & Stop Buttons ===
        button_frame = ttk.Frame(self.root)
        button_frame.grid(row=5, column=0, columnspan=3, pady=10)
        self.run_btn = ttk.Button(button_frame, text="Run Gobuster", command=self.start_gobuster)
        self.run_btn.pack(side="left", padx=5)
        self.stop_btn = ttk.Button(button_frame, text="Stop", command=self.stop_gobuster, state="disabled")
        self.stop_btn.pack(side="left", padx=5)

        # === Output Area ===
        ttk.Label(self.root, text="Output:").grid(row=6, column=0, sticky="nw", pady=(10,5))
        self.output_text = scrolledtext.ScrolledText(self.root, height=20, state="disabled", bg="#1e1e1e", fg="#00ff00", font=("Consolas", 10))
        self.output_text.grid(row=7, column=0, columnspan=3, sticky="nsew", pady=5)

        # Configure grid weights
        self.root.grid_rowconfigure(7, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
    #=== Wordlist Browse ===
    def browse_wordlist(self):
        file = filedialog.askopenfilename(
            title="Select Wordlist",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file:
            self.wordlist_var.set(file) #Set wordlist variable

    #=== Start Gobuster ===
    def start_gobuster(self):
        url = self.url_var.get().strip()
        wordlist = self.wordlist_var.get().strip()
        #=== Input Validation ===
        if not url.startswith("http"):
            messagebox.showerror("Error", "URL must start with http:// or https://")
            return
        if not os.path.isfile(wordlist):
            messagebox.showerror("Error", f"Wordlist not found:\n{wordlist}")
            return

        # Build command
        cmd = ["gobuster", "dir", "-u", url, "-w", wordlist, "-t", self.threads_var.get()]

        extensions = self.ext_var.get().strip()
        if extensions:
            cmd += ["-x", extensions.replace(" ", "")]

        codes = self.codes_var.get().strip()
        if codes:
            cmd += ["-s", codes.replace(" ", "")]

        cmd += ["--wildcard"]  # Suppress wildcard responses

        # Disable run button, enable stop
        self.run_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.output_text.config(state="normal")
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state="disabled")

        # Run in thread
        threading.Thread(target=self.run_command, args=(cmd,), daemon=True).start()

    #=== Run Command ===
    def run_command(self, cmd):
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            self.output_text.config(state="normal")
            self.output_text.insert(tk.END, f"Running: {' '.join(cmd)}\n\n")
            self.output_text.config(state="disabled")

            for line in self.process.stdout:
                if line.strip():
                    self.output_text.config(state="normal")
                    self.output_text.insert(tk.END, line)
                    self.output_text.see(tk.END)
                    self.output_text.config(state="disabled")
                    self.root.update_idletasks()

            self.process.wait()
        except Exception as e:
            self.append_output(f"\nError: {e}\n")
        finally:
            self.append_output("\nGobuster finished.\n")
            self.reset_buttons()

    def append_output(self, text):
        self.output_text.config(state="normal")
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)
        self.output_text.config(state="disabled")

    def stop_gobuster(self):
        if self.process:
            self.process.terminate()
            self.append_output("\nStopped by user.\n")
        self.reset_buttons()

    def reset_buttons(self):
        self.run_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.process = None


if __name__ == "__main__":
    root = tk.Tk()
    app = GobusterGUI(root)
    root.mainloop()