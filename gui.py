import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, Menu, Frame, BOTH, LEFT, RIGHT, X, Y, BOTTOM
import threading
import json
import csv
from parser import parse_log_file, validate_cookies

class StealerParserGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lexfo Stealer Log Parser")
        self.file_paths = []

        # Menu bar
        menubar = Menu(root)
        file_menu = Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open", command=self.browse_files)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=root.quit)
        menubar.add_cascade(label="File", menu=file_menu)
        help_menu = Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        root.config(menu=menubar)

        # Main frame
        main_frame = Frame(root)
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # File selection
        file_frame = Frame(main_frame)
        file_frame.pack(fill=X)
        tk.Label(file_frame, text="Selected Log Files:").pack(side=LEFT)
        self.file_label = tk.Label(file_frame, text="None")
        self.file_label.pack(side=LEFT, padx=5)
        tk.Button(file_frame, text="Browse", command=self.browse_files).pack(side=RIGHT)

        # Parse button
        tk.Button(main_frame, text="Parse & Validate", command=self.parse_and_validate).pack(pady=5)

        # Results box (scrollable)
        self.result_box = scrolledtext.ScrolledText(main_frame, height=20, width=90, wrap=tk.WORD)
        self.result_box.pack(fill=BOTH, expand=True)

        # Export buttons
        export_frame = Frame(main_frame)
        export_frame.pack(fill=X, pady=2)
        tk.Button(export_frame, text="Export as CSV", command=self.export_csv).pack(side=LEFT, padx=2)
        tk.Button(export_frame, text="Export as JSON", command=self.export_json).pack(side=LEFT, padx=2)

        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=BOTTOM, fill=X)

        self.last_results = []

    def browse_files(self):
        paths = filedialog.askopenfilenames(title="Select Log Files")
        if paths:
            self.file_paths = list(paths)
            self.file_label.config(text=f"{len(self.file_paths)} file(s) selected")
        else:
            self.file_label.config(text="None")

    def parse_and_validate(self):
        if not self.file_paths:
            messagebox.showerror("Error", "Please select at least one log file.")
            return
        self.status_var.set("Parsing and validating...")
        self.result_box.delete(1.0, tk.END)
        self.last_results = []
        def worker():
            for path in self.file_paths:
                self.result_box.insert(tk.END, f"File: {path}\n")
                try:
                    results = parse_log_file(path)
                    validated = validate_cookies(results.get("cookies", []))
                    results["validated_cookies"] = validated
                    self.last_results.append({"file": path, **results})
                    self.result_box.insert(tk.END, f"Parsed Results:\n{results}\n\n")
                except Exception as e:
                    self.result_box.insert(tk.END, f"Error processing {path}: {e}\n\n")
            self.status_var.set("Done.")
        threading.Thread(target=worker).start()

    def export_csv(self):
        if not self.last_results:
            messagebox.showinfo("Export", "No results to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline='', encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["file", "type", "data"])
                for result in self.last_results:
                    file = result.get("file", "")
                    for t in ["cookies", "validated_cookies", "passwords", "autofills", "credit_cards", "notes"]:
                        for entry in result.get(t, []):
                            writer.writerow([file, t, json.dumps(entry)])
            messagebox.showinfo("Export", f"Exported to {path}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def export_json(self):
        if not self.last_results:
            messagebox.showinfo("Export", "No results to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.last_results, f, indent=2)
            messagebox.showinfo("Export", f"Exported to {path}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def show_about(self):
        messagebox.showinfo("About", "Lexfo Stealer Log Parser\nEnhanced GUI Version")

if __name__ == "__main__":
    root = tk.Tk()
    app = StealerParserGUI(root)
    root.mainloop()
