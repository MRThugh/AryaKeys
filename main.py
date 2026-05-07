import customtkinter as ctk
import tkinter as tk
import random
import time
import json
from pathlib import Path
import datetime

# ==========================================
# TEXT PROVIDER
# ==========================================
class TextProvider:
    """Handles loading and providing text for the typing tests."""
    def __init__(self):
        # A small, embedded word and quote list
        self.texts = {
            "quotes": [
                "The quick brown fox jumps over the lazy dog.",
                "Pack my box with five dozen liquor jugs.",
                "How vexingly quick daft zebras jump!",
                "Any fool can write code that a computer can understand. Good programmers write code that humans can understand.",
                "First, solve the problem. Then, write the code.",
                "Experience is the name everyone gives to their mistakes.",
                "In order to understand recursion, one must first understand recursion.",
                "Perfection is achieved not when there is nothing more to add, but rather when there is nothing more to take away.",
                "Code is like humor. When you have to explain it, it's bad.",
                "The best way to predict the future is to invent it.",
            ],
            "words": [
                "the", "be", "to", "of", "and", "a", "in", "that", "have", "I", "it", "for", "not", "on", "with", "he", "as", "you", "do", "at",
                "this", "but", "his", "by", "from", "they", "we", "say", "her", "she", "or", "an", "will", "my", "one", "all", "would", "there",
                "their", "what", "so", "up", "out", "if", "about", "who", "get", "which", "go", "me", "when", "make", "can", "like", "time",
                "no", "just", "him", "know", "take", "person", "into", "year", "your", "good", "some", "could", "them", "see", "other", "than",
                "then", "now", "look", "only", "come", "its", "over", "think", "also", "back", "after", "use", "two", "how", "our", "work",
                "first", "well", "way", "even", "new", "want", "because", "any", "these", "give", "day", "most", "us"
            ]
        }

    def get_text(self, category="quotes", length=None):
        """
        Get text based on a category and length.
        For 'words', length is the number of words.
        For 'quotes', a random quote is returned.
        """
        if category == "words" and length:
            return " ".join(random.choices(self.texts["words"], k=length))
        return random.choice(self.texts["quotes"])


# ==========================================
# HISTORY MANAGER
# ==========================================
class HistoryManager:
    """Handles saving and loading test results to a local JSON file."""
    HISTORY_FILE = Path("aryakeys_history.json")
    MAX_HISTORY_ENTRIES = 500  # FIX 6: Limit history file size

    @classmethod
    def save_result(cls, result_data):
        """Appends a new result to the history file, keeping only the most recent entries."""
        history = cls.load_history()
        history.append(result_data)

        # FIX 6: Trim the history if it exceeds the limit
        if len(history) > cls.MAX_HISTORY_ENTRIES:
            history = history[-cls.MAX_HISTORY_ENTRIES:]

        try:
            with open(cls.HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=4, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving history: {e}")

    @classmethod
    def load_history(cls):
        """Loads all results, handling potential file corruption."""
        if not cls.HISTORY_FILE.exists():
            return []
        try:
            # Ensure reading with UTF-8
            with open(cls.HISTORY_FILE, "r", encoding="utf-8") as f:
                content = f.read()
                if not content: # File is empty
                    return []
                return json.loads(content)
        except (IOError, json.JSONDecodeError) as e:
            print(f"History file corrupted or unreadable, creating a new one. Error: {e}")
            # Create a backup of the corrupted file
            try:
                corrupt_file_path = cls.HISTORY_FILE.with_suffix(".corrupted.json")
                cls.HISTORY_FILE.rename(corrupt_file_path)
                print(f"Corrupted history file backed up to: {corrupt_file_path}")
            except OSError as backup_error:
                print(f"Could not back up corrupted file: {backup_error}")
            return []


# ==========================================
# STATS TRACKER
# ==========================================
class StatsTracker:
    """Tracks all statistics for a typing session."""
    def __init__(self, mode, value):
        self.mode = mode
        self.value = value
        self.reset()

    def reset(self):
        self.start_time = None
        self.end_time = None
        self.correct_chars = 0
        self.total_typed_chars = 0 # Length of the currently typed string
        self.keystrokes = 0       # FIX 2: True keystroke counter
        self.errors = 0
        self.is_running = False
        self.is_finished = False
        self.wpm_history = []
        self.last_wpm_log_time = 0

    def start(self):
        if not self.is_running and not self.is_finished:
            self.start_time = time.time()
            self.last_wpm_log_time = self.start_time
            self.is_running = True

    def stop(self):
        if self.is_running:
            self.end_time = time.time()
            self.is_running = False
            self.is_finished = True

    def log_keystroke(self):
        """FIX 2: Increments the true keystroke counter."""
        self.keystrokes += 1

    def get_elapsed_time(self):
        if self.start_time is None:
            return 0
        current_time = self.end_time or time.time()
        return current_time - self.start_time

    def update_on_keypress(self, typed_text, target_text):
        """Update stats based on the current typed text."""
        self.total_typed_chars = len(typed_text)
        
        correct_chars_count = 0
        # Iterate only up to the length of the typed text
        for i, typed_char in enumerate(typed_text):
            if i < len(target_text) and typed_char == target_text[i]:
                correct_chars_count += 1
        self.correct_chars = correct_chars_count
        self.errors = self.total_typed_chars - self.correct_chars

    def get_time_left(self):
        if not self.is_running or self.mode != 'time':
            return self.value
        
        elapsed = self.get_elapsed_time()
        left = self.value - elapsed
        return max(0, left)

    def get_wpm(self):
        """Calculates Words Per Minute, rounded for consistency."""
        elapsed_minutes = self.get_elapsed_time() / 60
        if elapsed_minutes == 0:
            return 0
        
        # Standard WPM formula: (all correct chars / 5) / minutes
        wpm = (self.correct_chars / 5) / elapsed_minutes
        return round(wpm) # FIX 5: Round WPM at the source

    def get_accuracy(self):
        if self.total_typed_chars == 0:
            return 100.0
        return (self.correct_chars / self.total_typed_chars) * 100

    def record_wpm_history(self):
        """Records a WPM data point, throttled to about once per second."""
        now = time.time()
        if now - self.last_wpm_log_time >= 1.0:
            elapsed_time = now - self.start_time
            current_wpm = self.get_wpm()
            # FIX 5: Use already rounded WPM
            self.wpm_history.append((round(elapsed_time, 2), current_wpm))
            self.last_wpm_log_time = now


# ==========================================
# TYPING ENGINE
# ==========================================
class TypingEngine:
    """Manages the state of the text being typed."""
    def __init__(self):
        self.target_text = ""
        self.typed_text = ""
        self.cursor_pos = 0

    def load_new_text(self, text):
        self.target_text = text
        self.typed_text = ""
        self.cursor_pos = 0

    def handle_key(self, key_input):
        """Processes a single key press (character or backspace)."""
        if key_input == "BackSpace":
            if self.cursor_pos > 0:
                self.typed_text = self.typed_text[:-1]
                self.cursor_pos -= 1
        # Check for a single, printable character and ensure we don't type past the end
        elif len(key_input) == 1 and self.cursor_pos < len(self.target_text):
            self.typed_text += key_input
            self.cursor_pos += 1
    
    def get_char_state(self, index):
        """Determines the state of a single character in the target text."""
        if index >= len(self.target_text):
            return "untyped" # Should not happen with current logic, but safe
        
        if index < len(self.typed_text):
            return "correct" if self.typed_text[index] == self.target_text[index] else "incorrect"
        else:
            return "untyped"


# ==========================================
# MAIN APPLICATION GUI
# ==========================================
class AryaKeysApp(ctk.CTk):
    # FIX 9: Constant for character tags
    CHAR_TAGS = ("correct", "incorrect", "untyped")

    def __init__(self):
        super().__init__()

        # --- Window Setup & Theming ---
        self.title("AryaKeys")
        self.geometry("1000x600")
        self.minsize(800, 500)
        
        ctk.set_appearance_mode("dark")
        self.configure(fg_color="#1d1e22")

        # --- Fonts and Colors ---
        self.font_main = ctk.CTkFont("Roboto Mono", 32)
        self.font_stats = ctk.CTkFont("Roboto", 28, "bold")
        self.font_stats_label = ctk.CTkFont("Roboto", 14)
        self.font_ui = ctk.CTkFont("Roboto", 16)
        self.font_result_title = ctk.CTkFont("Roboto", 32, "bold")
        self.font_result_stats = ctk.CTkFont("Roboto Mono", 20)

        self.COLOR_GOLD = "#e2b714"
        self.COLOR_TEXT = "#d1d0c5"
        self.COLOR_SUBTLE = "#646669"
        self.COLOR_ERROR = "#ca4754"
        self.COLOR_BG_DARK = "#1d1e22"
        self.COLOR_BG_LIGHT = "#2c2e31"
        
        # --- Core Components ---
        self.text_provider = TextProvider()
        self.engine = TypingEngine()
        self.stats = StatsTracker(mode='time', value=30)

        # --- State Management ---
        self.timer_id = None
        self.caret_timer_id = None
        self.caret_visible = True
        self.current_mode = 'time'
        self.current_value = 30

        # --- UI Initialization ---
        self._setup_ui()
        self.start_new_session()

    def _setup_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # --- Top Options Frame ---
        options_frame = ctk.CTkFrame(self, fg_color="transparent")
        options_frame.grid(row=0, column=0, pady=(20, 10), padx=40, sticky="ew")
        
        mode_options = ["time", "words"]
        self.mode_selector = ctk.CTkSegmentedButton(options_frame, values=mode_options, command=self._on_mode_change, font=self.font_ui, selected_color=self.COLOR_GOLD, selected_hover_color="#c29d0f", unselected_color=self.COLOR_BG_LIGHT)
        self.mode_selector.set('time')
        self.mode_selector.pack(side="left", padx=(0, 10))

        self.value_selector = ctk.CTkSegmentedButton(options_frame, command=self._on_value_change, font=self.font_ui, selected_color=self.COLOR_GOLD, selected_hover_color="#c29d0f", unselected_color=self.COLOR_BG_LIGHT)
        self._update_value_options('time')
        self.value_selector.pack(side="left")

        # --- Stats Frame ---
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.grid(row=1, column=0, pady=20, padx=40, sticky="ew")
        stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        # FIX 8: Rename wpm_label to main_metric_label for clarity
        self.main_metric_label = ctk.CTkLabel(stats_frame, text="0", font=self.font_stats, text_color=self.COLOR_GOLD)
        self.main_metric_label.grid(row=0, column=0, sticky="e", padx=20)
        
        self.acc_label = ctk.CTkLabel(stats_frame, text="100%", font=self.font_stats, text_color=self.COLOR_GOLD)
        self.acc_label.grid(row=0, column=1, sticky="w", padx=20)

        # --- Text Display Area ---
        self.text_display = ctk.CTkTextbox(self, font=self.font_main, wrap="word", fg_color="transparent", text_color=self.COLOR_SUBTLE, spacing1=10, spacing3=10, border_width=0, activate_scrollbars=False)
        self.text_display.grid(row=2, column=0, padx=60, pady=10, sticky="nsew")
        
        # Bind events
        self.text_display.bind("<KeyPress>", self._on_key_press)
        self.bind("<Control-r>", lambda e: self.start_new_session())
        self.bind("<Tab>", lambda e: self.start_new_session() if self.stats.is_finished else None)
        self.text_display.bind("<Button-1>", lambda e: self.text_display.focus_set()) # Refocus on click

        # FIX 10: Disable text selection via mouse drag to improve user experience
        self.text_display.bind("<B1-Motion>", lambda e: "break")
        self.text_display.bind("<Double-Button-1>", lambda e: "break")
        self.text_display.bind("<Triple-Button-1>", lambda e: "break")

        # Configure tags for character styling
        self.text_display.tag_config("correct", foreground=self.COLOR_TEXT)
        self.text_display.tag_config("incorrect", foreground=self.COLOR_ERROR)
        self.text_display.tag_config("untyped", foreground=self.COLOR_SUBTLE)
        self.text_display.tag_config("caret", background=self.COLOR_GOLD)

        # --- Result Overlay ---
        self.result_frame = ctk.CTkFrame(self, fg_color=self.COLOR_BG_LIGHT, corner_radius=15, border_width=2, border_color=self.COLOR_GOLD)
        
        result_title = ctk.CTkLabel(self.result_frame, text="Results", font=self.font_result_title, text_color=self.COLOR_GOLD)
        result_title.pack(pady=(20, 10))
        
        self.result_stats_frame = ctk.CTkFrame(self.result_frame, fg_color="transparent")
        self.result_stats_frame.pack(pady=10, padx=30, fill="x")

        btn_restart = ctk.CTkButton(self.result_frame, text="Next Test (Tab)", font=self.font_ui, fg_color=self.COLOR_GOLD, text_color=self.COLOR_BG_DARK, hover_color="#c29d0f", command=self.start_new_session, height=40)
        btn_restart.pack(pady=(15, 20), padx=30)
        
    def _on_mode_change(self, mode):
        self.current_mode = mode
        self._update_value_options(mode)
        self.start_new_session()

    def _update_value_options(self, mode):
        if mode == 'time':
            values = ["15", "30", "60"]
            self.current_value = 30
        else: # words
            values = ["10", "25", "50"]
            self.current_value = 25
            
        self.value_selector.configure(values=values)
        self.value_selector.set(str(self.current_value))

    def _on_value_change(self, value):
        self.current_value = int(value)
        self.start_new_session()

    def _cancel_timers(self):
        """Safely cancel all active after() timers."""
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None
        if self.caret_timer_id:
            self.after_cancel(self.caret_timer_id)
            self.caret_timer_id = None

    def start_new_session(self, event=None):
        self._cancel_timers()

        self.stats = StatsTracker(mode=self.current_mode, value=self.current_value)
        text_length = self.current_value if self.current_mode == 'words' else None
        category = 'words' if self.current_mode == 'words' else 'quotes'
        new_text = self.text_provider.get_text(category=category, length=text_length)
        self.engine.load_new_text(new_text)

        self.result_frame.place_forget()
        self.text_display.configure(state="normal")
        self.text_display.focus_set()
        
        # FIX 8: Use renamed label
        self.main_metric_label.configure(text=f"{self.current_value}" if self.current_mode == 'time' else "0")
        self.acc_label.configure(text="100%")
        
        self._initial_render()
        self._update_caret()
        self._toggle_caret_blink()
        return "break"

    def _on_key_press(self, event):
        if self.stats.is_finished:
            return "break"
        
        key_input = None
        # FIX 1: Safely check for printable characters
        if event.char and event.char.isprintable():
            key_input = event.char
        elif event.keysym == "BackSpace":
            key_input = "BackSpace"
        else:
            return "break" # Ignore other control keys

        # FIX 2: Log every valid keystroke (printable char or backspace)
        self.stats.log_keystroke()

        if not self.stats.is_running and key_input != "BackSpace":
            self.stats.start()
            self._update_timer()

        # --- Performance-optimized update ---
        if key_input == "BackSpace":
            if self.engine.cursor_pos > 0:
                self.engine.handle_key(key_input)
                self._update_char_style(self.engine.cursor_pos, "untyped")
        else: # Character typed
            prev_cursor_pos = self.engine.cursor_pos
            self.engine.handle_key(key_input)
            if self.engine.cursor_pos > prev_cursor_pos:
                new_state = self.engine.get_char_state(prev_cursor_pos)
                self._update_char_style(prev_cursor_pos, new_state)

        self.stats.update_on_keypress(self.engine.typed_text, self.engine.target_text)
        self._update_caret()
        
        # --- Completion Checks ---
        if self.current_mode == 'words' and self.engine.cursor_pos == len(self.engine.target_text):
            self.end_session()
        
        return "break"

    def _initial_render(self):
        """Performs a full render of the text, only at the start of a session."""
        self.text_display.delete("1.0", "end")
        self.text_display.insert("1.0", self.engine.target_text)
        
        # FIX 3: Use "end-1c" to avoid tagging the trailing newline
        self.text_display.tag_add("untyped", "1.0", "end-1c")
            
    def _update_char_style(self, char_index, state):
        """Efficiently updates the style of a single character."""
        start_index = self.text_display.index(f"1.0 + {char_index} chars")
        end_index = self.text_display.index(f"{start_index} + 1 char")

        # FIX 9: Use CHAR_TAGS constant
        for tag in self.CHAR_TAGS:
            self.text_display.tag_remove(tag, start_index, end_index)
        
        self.text_display.tag_add(state, start_index, end_index)

    def _update_caret(self):
        """Moves the caret to the current typing position."""
        self.text_display.tag_remove("caret", "1.0", "end")
        
        if not self.stats.is_finished:
            # FIX 4: Handle caret at the end of the text to prevent errors
            caret_char_to_highlight = self.engine.cursor_pos
            text_len = len(self.engine.target_text)
            
            # If text exists, ensure the caret highlights a valid character
            if text_len > 0:
                if caret_char_to_highlight >= text_len:
                    # If cursor is at or past the end, highlight the last character
                    caret_char_to_highlight = text_len - 1
                
                caret_pos_index = self.text_display.index(f"1.0 + {caret_char_to_highlight} chars")
                self.text_display.tag_add("caret", caret_pos_index, f"{caret_pos_index} + 1 char")
                self.caret_visible = True

                # Always ensure the view scrolls to the *actual* cursor position
                scroll_pos_index = self.text_display.index(f"1.0 + {self.engine.cursor_pos} chars")
                self.text_display.see(scroll_pos_index)

    def _toggle_caret_blink(self):
        """Manages the blinking effect of the caret."""
        if self.caret_timer_id:
            self.after_cancel(self.caret_timer_id)

        if self.stats.is_finished:
            self.text_display.tag_config("caret", background="")
            return

        if self.caret_visible:
            self.text_display.tag_config("caret", background="")
        else:
            self.text_display.tag_config("caret", background=self.COLOR_GOLD)
        
        self.caret_visible = not self.caret_visible
        
        self.caret_timer_id = self.after(530, self._toggle_caret_blink)

    def _update_timer(self):
        # FIX 7: This guard is crucial to prevent a race condition. If end_session() is called,
        # it sets is_running to False. Any pending 'after' calls for this method
        # will be stopped here, ensuring the timer does not run after the session ends.
        if not self.stats.is_running:
            return

        wpm = self.stats.get_wpm()
        acc = self.stats.get_accuracy()
        
        if self.current_mode == 'time':
            time_left = self.stats.get_time_left()
            # FIX 8: Use renamed label
            self.main_metric_label.configure(text=str(int(time_left)))
            if time_left <= 0:
                self.end_session()
        else:
            # FIX 5 & 8: Use renamed label and already rounded WPM
            self.main_metric_label.configure(text=str(wpm))

        self.acc_label.configure(text=f"{acc:.0f}%")
        
        self.stats.record_wpm_history()
        
        self.timer_id = self.after(200, self._update_timer)

    def end_session(self):
        self.stats.stop()
        self._cancel_timers()
        
        final_wpm = self.stats.get_wpm()
        final_acc = self.stats.get_accuracy()
        
        if not self.stats.wpm_history:
            self.stats.record_wpm_history()
        
        result = {
            "timestamp": datetime.datetime.now().isoformat(),
            "wpm": final_wpm, # FIX 5: Already rounded
            "accuracy": round(final_acc),
            "errors": self.stats.errors,
            "keystrokes": self.stats.keystrokes, # FIX 2: Use true keystroke count
            "mode": f"{self.current_mode} {self.current_value}",
            "wpm_history": self.stats.wpm_history
        }
        HistoryManager.save_result(result)
        
        self._display_results(result)
        
        self.text_display.configure(state="disabled")
        self.text_display.tag_remove("caret", "1.0", "end")
            
    def _display_results(self, result):
        # Clear previous results
        for widget in self.result_stats_frame.winfo_children():
            widget.destroy()

        stats_to_show = {
            "wpm": f"{result['wpm']}",
            "acc": f"{result['accuracy']}%",
            "errors": f"{result['errors']}",
            "test": f"{result['mode']}"
        }
        
        self.result_stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        for i, (label, value) in enumerate(stats_to_show.items()):
            lbl_text = ctk.CTkLabel(self.result_stats_frame, text=label, font=self.font_stats_label, text_color=self.COLOR_SUBTLE)
            lbl_text.grid(row=i, column=0, sticky="w", pady=5)
            
            lbl_val = ctk.CTkLabel(self.result_stats_frame, text=value, font=self.font_result_stats, text_color=self.COLOR_TEXT)
            lbl_val.grid(row=i, column=1, sticky="e", pady=5)

        self.result_frame.place(relx=0.5, rely=0.5, anchor="center")

if __name__ == "__main__":
    app = AryaKeysApp()
    app.mainloop()
