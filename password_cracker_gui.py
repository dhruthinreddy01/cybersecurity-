#!/usr/bin/env python3

"""
Password Cracker GUI
A Tkinter-based GUI for the enhanced password cracker
"""

import json
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from datetime import datetime
import hashlib

# Import the PasswordCracker class from the main module
try:
    from passwordCraker import PasswordCracker, HASH_ALGORITHMS
except ImportError:
    # Fallback if import fails
    class PasswordCracker:
        def __init__(self, *args, **kwargs):
            pass
    
    HASH_ALGORITHMS = {
        'md5': hashlib.md5,
        'sha1': hashlib.sha1,
        'sha256': hashlib.sha256,
        'sha512': hashlib.sha512
    }

class PasswordCrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Enhanced Password Cracker")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Variables
        self.hash_value = tk.StringVar()
        self.hash_type = tk.StringVar(value="md5")
        self.wordlist_path = tk.StringVar()
        self.threads = tk.IntVar(value=4)
        self.use_rainbow = tk.BooleanVar()
        self.rainbow_path = tk.StringVar()
        self.output_path = tk.StringVar()
        
        # Create GUI
        self.create_widgets()
        
        # Cracking thread
        self.crack_thread = None
        self.is_cracking = False
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Enhanced Password Cracker", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Hash input section
        hash_frame = ttk.LabelFrame(main_frame, text="Hash Configuration", padding="10")
        hash_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        hash_frame.columnconfigure(1, weight=1)
        
        ttk.Label(hash_frame, text="Hash Value:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        hash_entry = ttk.Entry(hash_frame, textvariable=self.hash_value, width=50)
        hash_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Label(hash_frame, text="Hash Type:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        hash_type_combo = ttk.Combobox(hash_frame, textvariable=self.hash_type, 
                                      values=list(HASH_ALGORITHMS.keys()), state="readonly")
        hash_type_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))
        
        # Wordlist section
        wordlist_frame = ttk.LabelFrame(main_frame, text="Wordlist Configuration", padding="10")
        wordlist_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        wordlist_frame.columnconfigure(1, weight=1)
        
        ttk.Label(wordlist_frame, text="Wordlist File:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        wordlist_entry = ttk.Entry(wordlist_frame, textvariable=self.wordlist_path, width=50)
        wordlist_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        ttk.Button(wordlist_frame, text="Browse", command=self.browse_wordlist).grid(row=0, column=2)
        
        # Threads
        ttk.Label(wordlist_frame, text="Threads:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        threads_spin = ttk.Spinbox(wordlist_frame, from_=1, to=16, textvariable=self.threads, width=10)
        threads_spin.grid(row=1, column=1, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        
        # Rainbow table section
        rainbow_frame = ttk.LabelFrame(main_frame, text="Rainbow Table (Optional)", padding="10")
        rainbow_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        rainbow_frame.columnconfigure(1, weight=1)
        
        rainbow_check = ttk.Checkbutton(rainbow_frame, text="Use Rainbow Table", 
                                       variable=self.use_rainbow, command=self.toggle_rainbow)
        rainbow_check.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(rainbow_frame, text="Rainbow Table File:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10))
        rainbow_entry = ttk.Entry(rainbow_frame, textvariable=self.rainbow_path, width=50, state="disabled")
        rainbow_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        self.rainbow_button = ttk.Button(rainbow_frame, text="Browse", command=self.browse_rainbow, state="disabled")
        self.rainbow_button.grid(row=1, column=2)
        
        # Output section
        output_frame = ttk.LabelFrame(main_frame, text="Output Configuration", padding="10")
        output_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Output File (Optional):").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        output_entry = ttk.Entry(output_frame, textvariable=self.output_path, width=50)
        output_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        ttk.Button(output_frame, text="Browse", command=self.browse_output).grid(row=0, column=2)
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=10)
        
        self.crack_button = ttk.Button(button_frame, text="Start Cracking", command=self.start_cracking)
        self.crack_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="Generate Rainbow Table", command=self.generate_rainbow).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Clear", command=self.clear_all).pack(side=tk.LEFT)
        
        # Progress section
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="10")
        progress_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        progress_frame.columnconfigure(0, weight=1)
        progress_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        self.progress_var = tk.StringVar(value="Ready")
        ttk.Label(progress_frame, textvariable=self.progress_var).grid(row=0, column=0, sticky=tk.W)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Log area
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="10")
        log_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Initial log message
        self.log("Enhanced Password Cracker GUI Ready")
        self.log("Select a wordlist and enter a hash to begin")
    
    def toggle_rainbow(self):
        """Enable/disable rainbow table controls."""
        if self.use_rainbow.get():
            self.rainbow_path.set("")
            self.root.after(0, lambda: self.rainbow_path.set(""))
            self.root.after(0, lambda: self.rainbow_button.config(state="normal"))
        else:
            self.rainbow_path.set("")
            self.rainbow_button.config(state="disabled")
    
    def browse_wordlist(self):
        """Browse for wordlist file."""
        filename = filedialog.askopenfilename(
            title="Select Wordlist File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.wordlist_path.set(filename)
    
    def browse_rainbow(self):
        """Browse for rainbow table file."""
        filename = filedialog.askopenfilename(
            title="Select Rainbow Table File",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.rainbow_path.set(filename)
    
    def browse_output(self):
        """Browse for output file."""
        filename = filedialog.asksaveasfilename(
            title="Save Report As",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.output_path.set(filename)
    
    def log(self, message):
        """Add message to log area."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def validate_inputs(self):
        """Validate all inputs before starting."""
        if not self.hash_value.get().strip():
            messagebox.showerror("Error", "Please enter a hash value")
            return False
        
        if not self.wordlist_path.get().strip():
            messagebox.showerror("Error", "Please select a wordlist file")
            return False
        
        if not os.path.exists(self.wordlist_path.get()):
            messagebox.showerror("Error", "Wordlist file does not exist")
            return False
        
        if self.use_rainbow.get() and self.rainbow_path.get().strip():
            if not os.path.exists(self.rainbow_path.get()):
                messagebox.showerror("Error", "Rainbow table file does not exist")
                return False
        
        return True
    
    def start_cracking(self):
        """Start the password cracking process in a separate thread."""
        if self.is_cracking:
            return
        
        if not self.validate_inputs():
            return
        
        self.is_cracking = True
        self.crack_button.config(state="disabled")
        self.progress_bar.start()
        self.progress_var.set("Cracking password...")
        
        # Start cracking in separate thread
        self.crack_thread = threading.Thread(target=self.crack_password)
        self.crack_thread.daemon = True
        self.crack_thread.start()
    
    def crack_password(self):
        """Password cracking logic."""
        try:
            # Create cracker instance
            cracker = PasswordCracker(
                hash_value=self.hash_value.get().strip(),
                hash_type=self.hash_type.get(),
                wordlist_path=self.wordlist_path.get(),
                max_workers=self.threads.get(),
                rainbow_table_path=self.rainbow_path.get() if self.use_rainbow.get() else None
            )
            
            self.log(f"Starting password crack for {self.hash_type.get()} hash")
            self.log(f"Using wordlist: {self.wordlist_path.get()}")
            self.log(f"Threads: {self.threads.get()}")
            
            if self.use_rainbow.get() and self.rainbow_path.get():
                self.log("Loading rainbow table...")
                cracker.load_rainbow_table()
            
            # Start cracking
            result = cracker.crack_password()
            
            # Generate report
            output_file = self.output_path.get() if self.output_path.get() else None
            report = cracker.generate_report(output_file)
            
            # Update GUI
            self.root.after(0, self.cracking_complete, result, report)
            
        except Exception as e:
            self.root.after(0, self.cracking_error, str(e))
    
    def cracking_complete(self, result, report):
        """Handle completion of password cracking."""
        self.is_cracking = False
        self.crack_button.config(state="normal")
        self.progress_bar.stop()
        
        if result:
            time_taken = report["results"]["time_taken_seconds"]
            self.progress_var.set(f"SUCCESS: Password found in {time_taken:.2f} seconds")
            self.log(f"SUCCESS: Password cracked in {time_taken:.2f} seconds")
            self.log(f"Password: {result}")
            messagebox.showinfo("Success", f"Password found: {result}")
        else:
            self.progress_var.set("FAILED: Password not found")
            self.log("FAILED: Password not found in wordlist")
            messagebox.showwarning("Failed", "Password not found in wordlist")
    
    def cracking_error(self, error_message):
        """Handle errors during password cracking."""
        self.is_cracking = False
        self.crack_button.config(state="normal")
        self.progress_bar.stop()
        self.progress_var.set("ERROR: Cracking failed")
        self.log(f"ERROR: {error_message}")
        messagebox.showerror("Error", f"Cracking failed: {error_message}")
    
    def generate_rainbow(self):
        """Generate rainbow table from wordlist."""
        if not self.wordlist_path.get().strip():
            messagebox.showerror("Error", "Please select a wordlist file first")
            return
        
        if not os.path.exists(self.wordlist_path.get()):
            messagebox.showerror("Error", "Wordlist file does not exist")
            return
        
        # Ask for rainbow table save location
        filename = filedialog.asksaveasfilename(
            title="Save Rainbow Table As",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            # Create cracker instance for rainbow table generation
            cracker = PasswordCracker(
                hash_value="dummy",  # Dummy hash for generation
                hash_type=self.hash_type.get(),
                wordlist_path=self.wordlist_path.get(),
                max_workers=self.threads.get(),
                rainbow_table_path=filename
            )
            
            self.log(f"Generating rainbow table for {self.hash_type.get()}...")
            cracker.generate_rainbow_table()
            self.log(f"Rainbow table saved to: {filename}")
            messagebox.showinfo("Success", f"Rainbow table generated and saved to:\n{filename}")
            
        except Exception as e:
            self.log(f"ERROR generating rainbow table: {e}")
            messagebox.showerror("Error", f"Failed to generate rainbow table: {e}")
    
    def clear_all(self):
        """Clear all inputs and log."""
        self.hash_value.set("")
        self.wordlist_path.set("")
        self.rainbow_path.set("")
        self.output_path.set("")
        self.use_rainbow.set(False)
        self.threads.set(4)
        self.hash_type.set("md5")
        self.log_text.delete(1.0, tk.END)
        self.log("All fields cleared")
        self.progress_var.set("Ready")

def main():
    """Main function to run the GUI."""
    root = tk.Tk()
    app = PasswordCrackerGUI(root)
    
    # Configure window close
    def on_closing():
        if app.is_cracking:
            if messagebox.askokcancel("Quit", "Password cracking in progress. Are you sure you want to quit?"):
                root.destroy()
        else:
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main() 