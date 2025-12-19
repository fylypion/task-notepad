import tkinter as tk
from tkinter import messagebox
import json
import os

class TaskNotepad:
    def __init__(self, root):
        self.root = root
        self.root.title("📝 Current Tasks")
        self.root.geometry("400x550")
        
        # Dark orange gradient background
        self.root.configure(bg="#CC5500")
        
        # Make window always on top by default
        self.always_on_top = True
        self.root.attributes('-topmost', True)
        
        # Allow window resizing
        self.root.resizable(True, True)
        
        # File to store notes and settings
        self.notes_file = os.path.join(os.path.expanduser("~"), ".task_notepad.json")
        
        # Hidden state
        self.is_hidden = False
        
        # Create header frame
        self.header_frame = tk.Frame(root, bg="#CC5500", height=40)
        self.header_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        # Title label
        self.title_label = tk.Label(
            self.header_frame,
            text="📝 Current Tasks",
            bg="#CC5500",
            fg="#FFFFFF",
            font=("Arial", 12, "bold")
        )
        self.title_label.pack(side=tk.LEFT)
        
        # Button container on the right
        self.button_container = tk.Frame(self.header_frame, bg="#CC5500")
        self.button_container.pack(side=tk.RIGHT)
        
        # Hide button
        self.hide_btn = tk.Button(
            self.button_container,
            text="👁 Hide",
            bg="#8B3A00",
            fg="#FF8C00",
            font=("Arial", 9),
            relief=tk.FLAT,
            cursor="hand2",
            padx=8,
            pady=5,
            command=self.toggle_hide
        )
        self.hide_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # On Top toggle button
        self.ontop_btn = tk.Button(
            self.button_container,
            text="📌 On Top",
            bg="#8B3A00",
            fg="#FF8C00",
            font=("Arial", 9),
            relief=tk.FLAT,
            cursor="hand2",
            padx=8,
            pady=5,
            command=self.toggle_on_top
        )
        self.ontop_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Clear button
        self.clear_btn = tk.Button(
            self.button_container,
            text="✕ Clear",
            bg="#8B3A00",
            fg="#FF8C00",
            font=("Arial", 9),
            relief=tk.FLAT,
            cursor="hand2",
            padx=8,
            pady=5,
            command=self.clear_text
        )
        self.clear_btn.pack(side=tk.LEFT)
        
        # Opacity control frame
        self.opacity_frame = tk.Frame(root, bg="#CC5500")
        self.opacity_frame.pack(fill=tk.X, padx=10, pady=(5, 5))
        
        self.opacity_label = tk.Label(
            self.opacity_frame,
            text="Opacity:",
            bg="#CC5500",
            fg="#FFFFFF",
            font=("Arial", 9)
        )
        self.opacity_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.opacity_slider = tk.Scale(
            self.opacity_frame,
            from_=10,
            to=100,
            orient=tk.HORIZONTAL,
            bg="#8B3A00",
            fg="#FF8C00",
            troughcolor="#000000",
            highlightthickness=0,
            relief=tk.FLAT,
            command=self.update_opacity
        )
        self.opacity_slider.set(100)
        self.opacity_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.opacity_value_label = tk.Label(
            self.opacity_frame,
            text="100%",
            bg="#CC5500",
            fg="#FFFFFF",
            font=("Arial", 9),
            width=4
        )
        self.opacity_value_label.pack(side=tk.LEFT)
        
        # Create text frame with gradient effect
        self.text_frame = tk.Frame(root, bg="#8B3A00", padx=2, pady=2)
        self.text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))
        
        # Create text widget with black background and bright orange text
        self.text_area = tk.Text(
            self.text_frame,
            bg="#000000",
            fg="#FF8C00",
            font=("Arial", 14),
            wrap=tk.WORD,
            relief=tk.FLAT,
            padx=15,
            pady=15,
            insertbackground="#FF8C00",
            selectbackground="#8B3A00",
            selectforeground="#FFD700"
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Create hide overlay (initially hidden)
        self.hide_overlay = tk.Frame(self.text_frame, bg="#000000")
        self.hide_label = tk.Label(
            self.hide_overlay,
            text="Nothing to see here",
            bg="#000000",
            fg="#FF8C00",
            font=("Arial", 24, "bold")
        )
        self.hide_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Load saved notes and settings
        self.load_data()
        
        # Auto-save on text change
        self.text_area.bind('<<Modified>>', self.on_text_change)
        
        # Save on window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Focus on text area
        self.text_area.focus()
        
    def update_opacity(self, value):
        opacity = int(value) / 100.0
        self.root.attributes('-alpha', opacity)
        self.opacity_value_label.config(text=f"{value}%")
    
    def toggle_on_top(self):
        self.always_on_top = not self.always_on_top
        self.root.attributes('-topmost', self.always_on_top)
        if self.always_on_top:
            self.ontop_btn.config(bg="#2F5F2F", fg="#90EE90")  # Green when active
        else:
            self.ontop_btn.config(bg="#8B3A00", fg="#FF8C00")  # Normal color
    
    def toggle_hide(self):
        self.is_hidden = not self.is_hidden
        if self.is_hidden:
            self.hide_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.hide_btn.config(bg="#2F5F2F", fg="#90EE90")  # Green when active
        else:
            self.hide_overlay.place_forget()
            self.hide_btn.config(bg="#8B3A00", fg="#FF8C00")  # Normal color
    
    def on_text_change(self, event=None):
        if self.text_area.edit_modified():
            self.save_data()
            self.text_area.edit_modified(False)
    
    def save_data(self):
        try:
            content = self.text_area.get("1.0", tk.END).strip()
            data = {
                "notes": content,
                "opacity": self.opacity_slider.get(),
                "always_on_top": self.always_on_top
            }
            with open(self.notes_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Error saving: {e}")
    
    def load_data(self):
        try:
            if os.path.exists(self.notes_file):
                with open(self.notes_file, 'r') as f:
                    data = json.load(f)
                    
                    # Load notes
                    self.text_area.insert("1.0", data.get("notes", ""))
                    
                    # Load opacity
                    opacity = data.get("opacity", 100)
                    self.opacity_slider.set(opacity)
                    self.update_opacity(opacity)
                    
                    # Load always on top setting
                    self.always_on_top = data.get("always_on_top", True)
                    self.root.attributes('-topmost', self.always_on_top)
                    if self.always_on_top:
                        self.ontop_btn.config(bg="#2F5F2F", fg="#90EE90")
        except Exception as e:
            print(f"Error loading: {e}")
    
    def clear_text(self):
        if self.text_area.get("1.0", tk.END).strip():
            response = messagebox.askyesno("Clear All", "Clear all text?")
            if response:
                self.text_area.delete("1.0", tk.END)
                self.save_data()
                self.text_area.focus()
    
    def on_closing(self):
        self.save_data()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskNotepad(root)
    root.mainloop()