import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import google.generativeai as genai
import threading
from datetime import datetime
import os


class GeminiChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Gemini AI Chatbot")
        self.root.geometry("800x600")
        self.root.configure(bg="#6209E9")

        # Initialize variables
        self.chatbot = None
        self.chat_history = []

        # Create GUI elements
        self.create_widgets()

        # Configure styles
        self.configure_styles()

    def configure_styles(self):
        """Configure custom styles for widgets"""
        style = ttk.Style()
        style.theme_use("clam")

        # Configure button styles
        style.configure(
            "Send.TButton",
            background="#4CAF50",
            foreground="white",
            font=("Arial", 10, "bold"),
        )

        style.configure(
            "Clear.TButton", background="#f44336", foreground="white", font=("Arial", 9)
        )

        style.configure(
            "Export.TButton",
            background="#2196F3",
            foreground="white",
            font=("Arial", 9),
        )

    def create_widgets(self):
        """Create and arrange GUI widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # Title and status dot frame
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=tk.W)

        self.status_dot = tk.Canvas(
            title_frame, width=12, height=12, bg="#f0f0f0", highlightthickness=0
        )
        self.status_dot_oval = self.status_dot.create_oval(
            2, 2, 10, 10, fill="orange", outline="gray"
        )
        self.status_dot.pack(side=tk.LEFT, padx=(0, 5))

        title_label = ttk.Label(
            title_frame, text="Gemini AI Chatbot", font=("Arial", 16, "bold")
        )
        title_label.pack(side=tk.LEFT)

        # Chat display frame
        chat_frame = ttk.LabelFrame(main_frame, text="Chat", padding="10")
        chat_frame.grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10)
        )
        chat_frame.columnconfigure(0, weight=1)
        chat_frame.rowconfigure(0, weight=1)

        # Chat display area
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            width=70,
            height=20,
            font=("Arial", 10),
            state=tk.DISABLED,
            bg="#ffffff",
            relief=tk.SUNKEN,
            borderwidth=2,
        )
        self.chat_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure text tags for different message types
        self.chat_display.tag_config(
            "user", foreground="#1976D2", font=("Arial", 10, "bold")
        )
        self.chat_display.tag_config(
            "bot", foreground="#388E3C", font=("Arial", 10, "bold")
        )
        self.chat_display.tag_config(
            "timestamp", foreground="#666666", font=("Arial", 8)
        )
        self.chat_display.tag_config("error", foreground="#D32F2F")

        # Input frame
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )
        input_frame.columnconfigure(0, weight=1)

        # Message input
        self.message_entry = tk.Text(
            input_frame, height=3, wrap=tk.WORD, font=("Arial", 10)
        )
        self.message_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))

        # Bind the Enter and Shift+Enter keys
        self.message_entry.bind("<Return>", self.send_message_event)
        self.message_entry.bind("<Shift-Return>", self.new_line_event)

        # Send button
        self.send_btn = ttk.Button(
            input_frame,
            text="Send\n(Enter)",
            style="Send.TButton",
            command=self.send_message,
            state=tk.DISABLED,
        )
        self.send_btn.grid(row=0, column=1)

        # Control buttons frame
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))

        self.clear_btn = ttk.Button(
            control_frame,
            text="Clear Chat",
            style="Clear.TButton",
            command=self.clear_chat,
        )
        self.clear_btn.grid(row=0, column=0)

        # Status bar
        self.status_bar = ttk.Label(
            main_frame, text="Ready", relief=tk.SUNKEN, anchor=tk.W
        )
        self.status_bar.grid(
            row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0)
        )

        # Add welcome message and auto-connect
        self.add_message(
            "System", "Welcome to Gemini AI Chatbot! Checking for API key...", "bot"
        )

        # Auto-connect on startup
        self.root.after(1000, self.connect_to_gemini)

    def load_api_key(self):
        """Load API key from key.txt file"""
        try:
            key_file_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "key.txt"
            )
            if not os.path.exists(key_file_path):
                return None
            with open(key_file_path, "r", encoding="utf-8") as f:
                api_key = f.read().strip()
            if not api_key:
                return None
            return api_key
        except Exception as e:
            print(f"Error loading API key: {str(e)}")
            return None

    def set_status_dot_color(self, color):
        """Changes the color of the status dot."""
        self.status_dot.itemconfig(self.status_dot_oval, fill=color)

    def connect_to_gemini(self):
        """Connect to Gemini API using key from file"""
        self.set_status_dot_color("orange")
        api_key = self.load_api_key()

        if not api_key:
            error_msg = (
                "API key not found! Please create a 'key.txt' file in the same directory "
                "as this script and paste your Gemini API key inside it."
            )
            messagebox.showerror("API Key Missing", error_msg)
            self.set_status_dot_color("red")
            self.add_message(
                "System", "Please create 'key.txt' file with your API key.", "error"
            )
            return

        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            self.chatbot = model.start_chat(history=[])

            self.set_status_dot_color("green")
            self.send_btn.config(state=tk.NORMAL)
            self.status_bar.config(text="Connected to Gemini API")

            self.add_message("System", "Successfully connected to Gemini API!", "bot")

        except Exception as e:
            error_msg = f"Failed to connect to Gemini API: {str(e)}"
            messagebox.showerror("Connection Error", error_msg)
            self.set_status_dot_color("red")
            self.add_message("System", f"Connection failed: {str(e)}", "error")

    def add_message(self, sender, message, tag=""):
        """Add a message to the chat display"""
        self.chat_display.config(state=tk.NORMAL)

        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")

        # Add sender and message
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        self.chat_display.insert(tk.END, f"{message}\n\n")

        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

        # Store in history
        self.chat_history.append(
            {"timestamp": timestamp, "sender": sender, "message": message}
        )

    def send_message_event(self, event):
        """Handle Enter key press to send the message"""
        self.send_message()
        return "break"

    def new_line_event(self, event):
        """Handle Shift+Enter key press to insert a new line"""
        self.message_entry.insert(tk.INSERT, "\n")
        return "break"

    def send_message(self):
        """Send message to Gemini and display response"""
        if not self.chatbot:
            messagebox.showerror(
                "Error", "Not connected to Gemini API. Please check your key.txt file."
            )
            return

        message = self.message_entry.get("1.0", tk.END).strip()
        if not message:
            return

        # Clear input
        self.message_entry.delete("1.0", tk.END)

        # Add user message
        self.add_message("You", message, "user")

        # Disable send button
        self.send_btn.config(state=tk.DISABLED)
        self.status_bar.config(text="Gemini is thinking...")

        # Send message in separate thread
        threading.Thread(target=self.get_response, args=(message,), daemon=True).start()

    def get_response(self, message):
        """Get response from Gemini (runs in separate thread)"""
        try:
            response = self.chatbot.send_message(message)
            self.root.after(0, self.display_response, response.text)
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.root.after(0, self.display_error, error_msg)

    def display_response(self, response):
        """Display Gemini's response"""
        self.add_message("Gemini", response, "bot")
        self.send_btn.config(state=tk.NORMAL)
        self.status_bar.config(text="Ready")

    def display_error(self, error_msg):
        """Display error message"""
        self.add_message("Error", error_msg, "error")
        self.send_btn.config(state=tk.NORMAL)
        self.status_bar.config(text="Ready")

    def clear_chat(self):
        """Clear chat history"""
        if messagebox.askyesno("Confirm", "Clear all chat history?"):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete("1.0", tk.END)
            self.chat_display.config(state=tk.DISABLED)
            self.chat_history.clear()

            if self.chatbot:
                try:
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    self.chatbot = model.start_chat(history=[])
                except:
                    pass

            self.add_message("System", "Chat history cleared.", "bot")


def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = GeminiChatbotGUI(root)

    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")

    # Start the GUI
    root.mainloop()


if __name__ == "__main__":
    main()
