import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from scanner import Token, scan_file

def format_tokens_table(tokens: list[Token]):
    """Format tokens as a string table."""
    if not tokens:
        return "No tokens to display."

    headers = ("Lexeme", "Token")
    rows = [(t.tokenvalue, t.tokentype.name) for t in tokens]

    # compute column widths
    cols = list(zip(*([headers] + rows)))
    col_widths = [max(len(str(x)) for x in col) for col in cols]

    # header
    header_line = " | ".join(h.ljust(w) for h, w in zip(headers, col_widths))
    sep_line = "-+-".join("-" * w for w in col_widths)
    
    result = header_line + "\n" + sep_line + "\n"
    for row in rows:
        result += " | ".join(str(cell).ljust(w) for cell, w in zip(row, col_widths)) + "\n"
    
    return result


class ScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lexical Scanner")
        self.root.geometry("900x800")
        self.root.resizable(True, True)
        
        # Dark mode colors
        self.bg_color = "#1e1e1e"
        self.fg_color = "#d4d4d4"
        self.accent_color = "#007acc"
        self.button_bg = "#2d2d30"
        self.button_hover = "#3e3e42"
        self.text_bg = "#252526"
        self.border_color = "#3e3e42"
        
        # Configure root window
        self.root.configure(bg=self.bg_color)
        
        # Main frame
        main_frame = tk.Frame(root, bg=self.bg_color, padx=30, pady=20)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)  # Text areas container
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="Lexical Scanner", 
            font=('Segoe UI', 20, 'bold'),
            bg=self.bg_color,
            fg=self.accent_color
        )
        title_label.grid(row=0, column=0, pady=(0, 30))
        
        # Button frame
        button_frame = tk.Frame(main_frame, bg=self.bg_color)
        button_frame.grid(row=1, column=0, pady=(0, 20))
        
        # Custom button style
        btn_style = {
            'font': ('Segoe UI', 10),
            'bg': self.button_bg,
            'fg': self.fg_color,
            'activebackground': self.button_hover,
            'activeforeground': self.fg_color,
            'relief': tk.FLAT,
            'borderwidth': 0,
            'padx': 20,
            'pady': 10,
            'cursor': 'hand2'
        }
        
        # Select file button
        self.select_btn = tk.Button(
            button_frame, 
            text="📁 Select Input File", 
            command=self.select_file,
            **btn_style
        )
        self.select_btn.grid(row=0, column=0, padx=8)
        self.select_btn.bind('<Enter>', lambda e: self.select_btn.config(bg=self.button_hover))
        self.select_btn.bind('<Leave>', lambda e: self.select_btn.config(bg=self.button_bg))
        
        # Scan button
        self.scan_btn = tk.Button(
            button_frame, 
            text="▶ Scan", 
            command=self.scan_file,
            **btn_style
        )
        self.scan_btn.grid(row=0, column=1, padx=8)
        self.scan_btn.bind('<Enter>', lambda e: self.scan_btn.config(bg=self.button_hover))
        self.scan_btn.bind('<Leave>', lambda e: self.scan_btn.config(bg=self.button_bg))
        
        # Save button
        self.save_btn = tk.Button(
            button_frame, 
            text="💾 Save Output", 
            command=self.save_output,
            state='disabled',
            **btn_style
        )
        self.save_btn.grid(row=0, column=2, padx=8)
        self.save_btn.bind('<Enter>', lambda e: self.save_btn.config(bg=self.button_hover) if self.save_btn['state'] == 'normal' else None)
        self.save_btn.bind('<Leave>', lambda e: self.save_btn.config(bg=self.button_bg))
        
        # Container for side-by-side layout
        content_frame = tk.Frame(main_frame, bg=self.bg_color)
        content_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        content_frame.rowconfigure(1, weight=1)
        
        # Input file content frame (left side)
        input_label = tk.Label(
            content_frame, 
            text="Input File Content:", 
            font=('Segoe UI', 11, 'bold'),
            bg=self.bg_color,
            fg=self.fg_color,
            anchor=tk.W
        )
        input_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 5), padx=(0, 5))
        
        input_frame = tk.Frame(content_frame, bg=self.border_color, padx=1, pady=1)
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(0, weight=1)
        
        inner_input_frame = tk.Frame(input_frame, bg=self.text_bg)
        inner_input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        inner_input_frame.columnconfigure(0, weight=1)
        inner_input_frame.rowconfigure(0, weight=1)
        
        self.input_text = tk.Text(
            inner_input_frame,
            wrap=tk.NONE,
            font=('Consolas', 10),
            bg=self.text_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            selectbackground=self.accent_color,
            selectforeground='white',
            relief=tk.FLAT,
            padx=15,
            pady=15
        )
        input_scrollbar_y = tk.Scrollbar(inner_input_frame, orient=tk.VERTICAL, command=self.input_text.yview)
        input_scrollbar_x = tk.Scrollbar(inner_input_frame, orient=tk.HORIZONTAL, command=self.input_text.xview)
        self.input_text.config(yscrollcommand=input_scrollbar_y.set, xscrollcommand=input_scrollbar_x.set)
        
        self.input_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        input_scrollbar_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        input_scrollbar_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Output results frame (right side)
        output_label = tk.Label(
            content_frame, 
            text="Scan Results:", 
            font=('Segoe UI', 11, 'bold'),
            bg=self.bg_color,
            fg=self.fg_color,
            anchor=tk.W
        )
        output_label.grid(row=0, column=1, sticky=tk.W, pady=(0, 5), padx=(5, 0))
        
        output_frame = tk.Frame(content_frame, bg=self.border_color, padx=1, pady=1)
        output_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        
        inner_output_frame = tk.Frame(output_frame, bg=self.text_bg)
        inner_output_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        inner_output_frame.columnconfigure(0, weight=1)
        inner_output_frame.rowconfigure(0, weight=1)
        
        self.output_text = tk.Text(
            inner_output_frame,
            wrap=tk.NONE,
            font=('Consolas', 10),
            bg=self.text_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            selectbackground=self.accent_color,
            selectforeground='white',
            relief=tk.FLAT,
            padx=15,
            pady=15,
            state='disabled'
        )
        output_scrollbar_y = tk.Scrollbar(inner_output_frame, orient=tk.VERTICAL, command=self.output_text.yview)
        output_scrollbar_x = tk.Scrollbar(inner_output_frame, orient=tk.HORIZONTAL, command=self.output_text.xview)
        self.output_text.config(yscrollcommand=output_scrollbar_y.set, xscrollcommand=output_scrollbar_x.set)
        
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        output_scrollbar_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        output_scrollbar_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Status bar
        self.status_label = tk.Label(
            main_frame,
            text="Ready",
            font=('Segoe UI', 9),
            bg=self.button_bg,
            fg=self.fg_color,
            anchor=tk.W,
            padx=15,
            pady=8
        )
        self.status_label.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(15, 0))
        
        self.input_file = None
        self.current_result = ""
    
    def select_file(self):
        filename = filedialog.askopenfilename(
            title="Select Input File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.input_file = filename
            self.status_label.config(text=f"✓ Selected: {filename}")
            
            # Display file content
            try:
                with open(filename, 'r') as f:
                    content = f.read()
                
                self.input_text.delete(1.0, tk.END)
                self.input_text.insert(1.0, content)
            except Exception as e:
                self.input_text.delete(1.0, tk.END)
                self.input_text.insert(1.0, f"Error reading file: {str(e)}")
    
    def scan_file(self):
        # Get text from input box
        input_text = self.input_text.get(1.0, tk.END).strip()
        
        if not input_text:
            messagebox.showerror("Error", "Please enter some text or select a file first")
            return
        
        try:
            # Write text to a temporary file and scan it
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as temp_file:
                temp_file.write(input_text)
                temp_filename = temp_file.name
            
            try:
                tokens = scan_file(temp_filename)
                result = format_tokens_table(tokens)
                self.current_result = result
                
                # Display results in output box
                self.output_text.config(state='normal')
                self.output_text.delete(1.0, tk.END)
                self.output_text.insert(1.0, result)
                self.output_text.config(state='disabled')
                
                self.status_label.config(text=f"✓ Scanned successfully: {len(tokens)} tokens found", fg=self.fg_color)
                self.save_btn.config(state='normal', bg=self.button_bg)
            finally:
                # Clean up temp file
                os.unlink(temp_filename)
            
        except Exception as e:
            error_msg = f"Error during scanning:\n{str(e)}"
            self.output_text.config(state='normal')
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(1.0, error_msg)
            self.output_text.config(state='disabled')
            self.status_label.config(text="✗ Error during scanning", fg='#f48771')
    
    def save_output(self):
        if not self.current_result:
            messagebox.showwarning("Warning", "No results to save")
            return
        
        try:
            with open('output.txt', 'w') as f:
                f.write(self.current_result)
            messagebox.showinfo("Success", "Results saved to output.txt")
            self.status_label.config(text="✓ Results saved to output.txt")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file: {str(e)}")
            self.status_label.config(text="✗ Failed to save file")


if __name__ == "__main__":
    root = tk.Tk()
    app = ScannerGUI(root)
    root.mainloop()
