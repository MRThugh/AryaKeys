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
                "the", "be", "to", "of", "and", "a", "in", "that", "have", "i", "it", "for", "not", "on", "with", "he", "as", "you", "do", "at",
                "this", "but", "his", "by", "from", "they", "we", "say", "her", "she", "or", "an", "will", "my", "one", "all", "would", "there",
                "their", "what", "so", "up", "out", "if", "about", "who", "get", "which", "go", "me", "when", "make", "can", "like", "time",
                "no", "just", "him", "know", "take", "person", "into", "year", "your", "good", "some", "could", "them", "see", "other", "than",
                "then", "now", "look", "only", "come", "its", "over", "think", "also", "back", "after", "use", "two", "how", "our", "work",
                "first", "well", "way", "even", "new", "want", "because", "any", "these", "give", "day", "most", "us"
            ]
        }

    def get_text(self, category="quotes", length=None):
        if category == "words" and length:
            return " ".join(random.choices(self.texts["words"], k=length))
        return random.choice(self.texts["quotes"])


# ==========================================
# HISTORY MANAGER
# ==========================================
class HistoryManager:
    """Handles saving and loading test results to a local JSON file."""
    HISTORY_FILE = Path("aryakeys_history.json")
    MAX_HISTORY_ENTRIES = 500

    @classmethod
    def save_result(cls, result_data):
        history = cls.load_history()
        history.append(result_data)

        if len(history) > cls.MAX_HISTORY_ENTRIES:
            history = history[-cls.MAX_HISTORY_ENTRIES:]

        try:
            with open(cls.HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=4, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving history: {e}")

    @classmethod
    def load_history(cls):
        if not cls.HISTORY_FILE.exists():
            return []
        try:
            with open(cls.HISTORY_FILE, "r", encoding="utf-8") as f:
                content = f.read()
                if not content.strip():
                    return []
                return json.loads(content)
        except (IOError, json.JSONDecodeError) as e:
            print(f"History file corrupted, creating new. Error: {e}")
            try:
                corrupt_file_path = cls.HISTORY_FILE.with_suffix(".corrupted.json")
                cls.HISTORY_FILE.rename(corrupt_file_path)
            except OSError:
                pass
            return []


# ==========================================
# STATS TRACKER
# ==========================================
class StatsTracker:
    """Tracks all statistics for a typing session, supporting pauses."""
    def __init__(self, mode, value):
        self.mode = mode
        self.value = value
        self.reset()

    def reset(self):
        self.start_time = None
        self.end_time = None
        self.paused_time = 0
        self.last_pause_start = None
        self.correct_chars = 0
        self.total_typed_chars = 0
        self.keystrokes = 0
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

    def pause(self):
        if self.is_running and self.last_pause_start is None:
            self.last_pause_start = time.time()

    def resume(self):
        if self.is_running and self.last_pause_start is not None:
            self.paused_time += time.time() - self.last_pause_start
            self.last_pause_start = None

    def stop(self):
        if self.is_running:
            self.end_time = time.time()
            self.is_running = False
            self.is_finished = True

    def log_keystroke(self):
        self.keystrokes += 1

    def get_elapsed_time(self):
        if self.start_time is None:
            return 0
        if self.last_pause_start is not None:
            return self.last_pause_start - self.start_time - self.paused_time
        current_time = self.end_time or time.time()
        return current_time - self.start_time - self.paused_time

    def update_on_keypress(self, typed_text, target_text):
        self.total_typed_chars = len(typed_text)
        correct_chars_count = 0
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
        elapsed = self.get_elapsed_time()
        if elapsed < 0.5:  # Avoid division by zero and extreme spikes in first half second
            return 0
        elapsed_minutes = elapsed / 60
        wpm = (self.correct_chars / 5) / elapsed_minutes
        return round(wpm)

    def get_accuracy(self):
        if self.total_typed_chars == 0:
            return 100.0
        return (self.correct_chars / self.total_typed_chars) * 100

    def record_wpm_history(self):
        if self.last_pause_start is not None:
            return  # Do not record while paused
        now = time.time()
        if now - self.last_wpm_log_time >= 1.0:
            elapsed_time = self.get_elapsed_time()
            current_wpm = self.get_wpm()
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
        if key_input == "BackSpace":
            if self.cursor_pos > 0:
                self.typed_text = self.typed_text[:-1]
                self.cursor_pos -= 1
        elif len(key_input) == 1 and self.cursor_pos < len(self.target_text):
            self.typed_text += key_input
            self.cursor_pos += 1
    
    def get_char_state(self, index):
        if index >= len(self.target_text):
            return "untyped"
        if index < len(self.typed_text):
            return "correct" if self.typed_text[index] == self.target_text[index] else "incorrect"
        else:
            return "untyped"


# ==========================================
# MAIN APPLICATION GUI
# ==========================================
class AryaKeysApp(ctk.CTk):
    CHAR_TAGS = ("correct", "incorrect", "untyped")

    def __init__(self):
        super().__init__()

        # --- Window Setup & Theming ---
        self.title("AryaKeys")
        self.geometry("1000x600")
        self.minsize(800, 500)
        
        ctk.set_appearance_mode("dark")
        self.COLOR_BG_DARK = "#2c2e31"
        self.COLOR_BG_LIGHT = "#1e1e24"
        self.COLOR_GOLD = "#e2b714"
        self.COLOR_TEXT = "#d1d0c5"
        self.COLOR_SUBTLE = "#646669"
        self.COLOR_ERROR = "#ca4754"

        self.configure(fg_color=self.COLOR_BG_DARK)

        # --- Fonts and Colors (Monospace fallback to keep carets synced) ---
        self.font_main = ctk.CTkFont("Consolas", 28)
        self.font_stats = ctk.CTkFont("Consolas", 28, "bold")
        self.font_stats_label = ctk.CTkFont("Consolas", 14)
        self.font_ui = ctk.CTkFont("Consolas", 16)
        self.font_result_title = ctk.CTkFont("Consolas", 32, "bold")
        self.font_result_stats = ctk.CTkFont("Consolas", 20)
        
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
        self.options_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.options_frame.grid(row=0, column=0, pady=(20, 10), padx=40, sticky="ew")
        
        mode_options = ["time", "words"]
        self.mode_selector = ctk.CTkSegmentedButton(
            self.options_frame, values=mode_options, command=self._on_mode_change, 
            font=self.font_ui, selected_color=self.COLOR_GOLD, 
            selected_hover_color="#c29d0f", unselected_color=self.COLOR_BG_LIGHT
        )
        self.mode_selector.set('time')
        self.mode_selector.pack(side="left", padx=(0, 10))

        self.value_selector = ctk.CTkSegmentedButton(
            self.options_frame, command=self._on_value_change, font=self.font_ui, 
            selected_color=self.COLOR_GOLD, selected_hover_color="#c29d0f", unselected_color=self.COLOR_BG_LIGHT
        )
        self._update_value_options('time')
        self.value_selector.pack(side="left")

        # --- Stats Frame ---
        self.stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame.grid(row=1, column=0, pady=10, padx=40, sticky="ew")
        self.stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.main_metric_label = ctk.CTkLabel(self.stats_frame, text="0", font=self.font_stats, text_color=self.COLOR_GOLD)
        self.main_metric_label.grid(row=0, column=0, sticky="e", padx=20)
        
        self.acc_label = ctk.CTkLabel(self.stats_frame, text="100%", font=self.font_stats, text_color=self.COLOR_GOLD)
        self.acc_label.grid(row=0, column=1, sticky="w", padx=20)

        # --- Text Display Area ---
        self.text_display = ctk.CTkTextbox(
            self, font=self.font_main, wrap="word", fg_color="transparent", 
            text_color=self.COLOR_SUBTLE, spacing1=10, spacing3=10, 
            border_width=0, activate_scrollbars=False
        )
        self.text_display.grid(row=2, column=0, padx=60, pady=10, sticky="nsew")
        
        # Bind events
        self.text_display.bind("<KeyPress>", self._on_key_press)
        self.bind("<Control-r>", lambda e: self.start_new_session())
        self.bind("<Tab>", self._on_tab_press)
        self.text_display.bind("<Button-1>", lambda e: self.text_display.focus_set())

        self.text_display.bind("<B1-Motion>", lambda e: "break")
        self.text_display.bind("<Double-Button-1>", lambda e: "break")
        self.text_display.bind("<Triple-Button-1>", lambda e: "break")

        # Configure tags for character styling
        self.text_display.tag_config("correct", foreground=self.COLOR_TEXT)
        self.text_display.tag_config("incorrect", foreground=self.COLOR_ERROR)
        self.text_display.tag_config("untyped", foreground=self.COLOR_SUBTLE)
        self.text_display.tag_config("caret", background=self.COLOR_GOLD, foreground=self.COLOR_BG_DARK)

        # --- Bottom Restart Hint (Monkeytype Style) ---
        self.restart_hint = ctk.CTkButton(
            self, text="↺  Tab - restart test", font=self.font_stats_label, 
            text_color=self.COLOR_SUBTLE, fg_color="transparent", 
            hover_color=self.COLOR_BG_LIGHT, command=self.start_new_session, width=150
        )
        self.restart_hint.grid(row=3, column=0, pady=(10, 20))

        # --- Focus Overlay (Pause State) ---
        self.focus_overlay = ctk.CTkFrame(self, fg_color=self.COLOR_BG_DARK, corner_radius=15)
        self.focus_label = ctk.CTkLabel(
            self.focus_overlay, text="Pause\n\nClick here to focus and resume", 
            font=self.font_stats, text_color=self.COLOR_GOLD
        )
        self.focus_label.pack(expand=True)
        self.focus_overlay.bind("<Button-1>", lambda e: self.text_display.focus_set())
        self.focus_label.bind("<Button-1>", lambda e: self.text_display.focus_set())
        
        self.text_display.bind("<FocusOut>", self._on_focus_out)
        self.text_display.bind("<FocusIn>", self._on_focus_in)

        # --- Result Overlay (Sleek Dashboard) ---
        self.result_frame = ctk.CTkFrame(self, fg_color=self.COLOR_BG_LIGHT, corner_radius=15, border_width=2, border_color=self.COLOR_GOLD)
        
        result_title = ctk.CTkLabel(self.result_frame, text="results", font=self.font_result_title, text_color=self.COLOR_GOLD)
        result_title.pack(pady=(15, 5))
        
        # Grid container inside result frame
        grid_container = ctk.CTkFrame(self.result_frame, fg_color="transparent")
        grid_container.pack(padx=30, pady=10)
        
        # Left side stats
        self.result_stats_frame = ctk.CTkFrame(grid_container, fg_color="transparent")
        self.result_stats_frame.grid(row=0, column=0, padx=(0, 20), sticky="ns")
        
        # Right side custom canvas chart
        self.result_chart_canvas = tk.Canvas(grid_container, bg=self.COLOR_BG_DARK, highlightthickness=0, width=450, height=180)
        self.result_chart_canvas.grid(row=0, column=1, padx=(20, 0), sticky="nsew")

        btn_restart = ctk.CTkButton(
            self.result_frame, text="Next Test (Tab)", font=self.font_ui, 
            fg_color=self.COLOR_GOLD, text_color=self.COLOR_BG_DARK, 
            hover_color="#c29d0f", command=self.start_new_session, height=40
        )
        btn_restart.pack(pady=(15, 20), padx=30)
        
    def _on_mode_change(self, mode):
        self.current_mode = mode
        self._update_value_options(mode)
        self.start_new_session()

    def _update_value_options(self, mode):
        if mode == 'time':
            values = ["15", "30", "60"]
            self.current_value = 30
        else:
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

    def _set_distraction_free(self, active):
        """Hides setup selectors during typing to simulate Monkeytype's focus mode."""
        if active:
            self.options_frame.grid_remove()
            self.restart_hint.grid_remove()
        else:
            self.options_frame.grid()
            self.restart_hint.grid()

    def start_new_session(self, event=None):
        self._cancel_timers()
        self._set_distraction_free(False)
        self.focus_overlay.place_forget()

        self.stats = StatsTracker(mode=self.current_mode, value=self.current_value)
        text_length = self.current_value if self.current_mode == 'words' else None
        category = 'words' if self.current_mode == 'words' else 'quotes'
        new_text = self.text_provider.get_text(category=category, length=text_length)
        self.engine.load_new_text(new_text)

        self.result_frame.place_forget()
        self.text_display.configure(state="normal")
        self.text_display.focus_set()
        
        self.main_metric_label.configure(text=f"{self.current_value}" if self.current_mode == 'time' else "0")
        self.acc_label.configure(text="100%")
        
        self._initial_render()
        self._update_caret()
        self._toggle_caret_blink()
        return "break"

    def _on_tab_press(self, event):
        self.start_new_session()
        return "break"

    def _on_focus_out(self, event=None):
        if not self.stats.is_finished:
            if self.stats.is_running:
                self.stats.pause()
            self.focus_overlay.place(relx=0.5, rely=0.5, anchor="center", relwidth=1.0, relheight=0.6)
            self.caret_visible = False
            self.text_display.tag_config("caret", background="")

    def _on_focus_in(self, event=None):
        self.focus_overlay.place_forget()
        if not self.stats.is_finished:
            if self.stats.is_running:
                self.stats.resume()
            self._update_caret()

    def _on_key_press(self, event):
        if self.stats.is_finished:
            return "break"
        
        key_input = None
        if event.char and event.char.isprintable():
            key_input = event.char
        elif event.keysym == "BackSpace":
            key_input = "BackSpace"
        else:
            return "break"

        self.stats.log_keystroke()

        if not self.stats.is_running and key_input != "BackSpace":
            self.stats.start()
            self._set_distraction_free(True)
            self._update_timer()

        if key_input == "BackSpace":
            if self.engine.cursor_pos > 0:
                self.engine.handle_key(key_input)
                self._update_char_style(self.engine.cursor_pos, "untyped")
        else:
            prev_cursor_pos = self.engine.cursor_pos
            self.engine.handle_key(key_input)
            if self.engine.cursor_pos > prev_cursor_pos:
                new_state = self.engine.get_char_state(prev_cursor_pos)
                self._update_char_style(prev_cursor_pos, new_state)

        self.stats.update_on_keypress(self.engine.typed_text, self.engine.target_text)
        self._update_caret()
        
        # Robust completion check for words mode (even with backspace recovery)
        if self.current_mode == 'words' and self.engine.cursor_pos >= len(self.engine.target_text):
            self.end_session()
        
        return "break"

    def _initial_render(self):
        self.text_display.delete("1.0", "end")
        self.text_display.insert("1.0", self.engine.target_text)
        self.text_display.tag_add("untyped", "1.0", "end-1c")
            
    def _update_char_style(self, char_index, state):
        start_index = self.text_display.index(f"1.0 + {char_index} chars")
        end_index = self.text_display.index(f"{start_index} + 1 char")

        for tag in self.CHAR_TAGS:
            self.text_display.tag_remove(tag, start_index, end_index)
        
        self.text_display.tag_add(state, start_index, end_index)

    def _update_caret(self):
        self.text_display.tag_remove("caret", "1.0", "end")
        
        if not self.stats.is_finished:
            caret_char_to_highlight = self.engine.cursor_pos
            text_len = len(self.engine.target_text)
            
            if text_len > 0:
                # Caret stays on the last character when reaching the end of text
                if caret_char_to_highlight >= text_len:
                    caret_char_to_highlight = text_len - 1
                
                caret_pos_index = self.text_display.index(f"1.0 + {caret_char_to_highlight} chars")
                self.text_display.tag_add("caret", caret_pos_index, f"{caret_pos_index} + 1 char")
                # Force caret tag to be on top of all correct/incorrect color styling
                self.text_display.tag_raise("caret")
                self.caret_visible = True

                scroll_pos_index = self.text_display.index(f"1.0 + {self.engine.cursor_pos} chars")
                self.text_display.see(scroll_pos_index)

    def _toggle_caret_blink(self):
        if self.caret_timer_id:
            self.after_cancel(self.caret_timer_id)

        if self.stats.is_finished or self.focus_overlay.winfo_ismapped():
            self.text_display.tag_config("caret", background="")
            return

        if self.caret_visible:
            self.text_display.tag_config("caret", background="")
        else:
            self.text_display.tag_config("caret", background=self.COLOR_GOLD, foreground=self.COLOR_BG_DARK)
        
        self.caret_visible = not self.caret_visible
        self.caret_timer_id = self.after(530, self._toggle_caret_blink)

    def _update_timer(self):
        if not self.stats.is_running:
            return

        wpm = self.stats.get_wpm()
        acc = self.stats.get_accuracy()
        
        if self.current_mode == 'time':
            time_left = self.stats.get_time_left()
            self.main_metric_label.configure(text=str(int(time_left)))
            if time_left <= 0:
                self.end_session()
                return
        else:
            self.main_metric_label.configure(text=str(wpm))

        self.acc_label.configure(text=f"{acc:.0f}%")
        self.stats.record_wpm_history()
        
        self.timer_id = self.after(200, self._update_timer)

    def end_session(self):
        self.stats.stop()
        self._cancel_timers()
        self._set_distraction_free(False)
        
        final_wpm = self.stats.get_wpm()
        final_acc = self.stats.get_accuracy()
        
        if not self.stats.wpm_history:
            self.stats.record_wpm_history()
        
        result = {
            "timestamp": datetime.datetime.now().isoformat(),
            "wpm": final_wpm,
            "accuracy": round(final_acc),
            "errors": self.stats.errors,
            "keystrokes": self.stats.keystrokes,
            "mode": f"{self.current_mode} {self.current_value}",
            "wpm_history": self.stats.wpm_history
        }
        HistoryManager.save_result(result)
        
        self._display_results(result)
        
        self.text_display.configure(state="disabled")
        # Ensure caret is completely turned off and cleaned up on end
        self.text_display.tag_config("caret", background="")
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
        
        # Render the custom trend line chart
        self.update_idletasks()  # Ensure widget geometry has updated
        self.after(50, lambda: self._draw_wpm_chart(self.result_chart_canvas, result['wpm_history']))

    def _draw_wpm_chart(self, canvas, history):
        """Draws a beautiful trend line of WPM progress over time with optimized dynamic scaling."""
        canvas.delete("all")
        if not history:
            return

        w = int(canvas.winfo_width())
        h = int(canvas.winfo_height())
        if w < 10 or h < 10:
            w, h = 450, 180

        padding_x = 35
        padding_y = 20

        times = [pt[0] for pt in history]
        wpms = [pt[1] for pt in history]

        max_time = max(times) if times else 1
        min_time = min(times) if times else 0
        
        # Dynamic Y-scaling considering min/max WPM and padding
        min_wpm = min(wpms) if wpms else 0
        max_wpm = max(wpms) if wpms else 1
        
        y_pad = 10
        grid_min = max(0, min_wpm - y_pad)
        grid_max = max_wpm + y_pad
        
        # Handle low range WPM flat lines nicely
        if grid_max - grid_min < 20:
            grid_max = grid_min + 20

        range_time = max_time - min_time if max_time != min_time else 1
        range_wpm = grid_max - grid_min

        # Axis Lines
        canvas.create_line(padding_x, h - padding_y, w - padding_x, h - padding_y, fill=self.COLOR_SUBTLE, width=1)
        canvas.create_line(padding_x, padding_y, padding_x, h - padding_y, fill=self.COLOR_SUBTLE, width=1)

        # Labels (Dynamic Range representation)
        canvas.create_text(padding_x - 18, padding_y, text=str(grid_max), fill=self.COLOR_SUBTLE, font=(self.font_stats_label.cget("family"), 9))
        canvas.create_text(padding_x - 18, h - padding_y, text=str(grid_min), fill=self.COLOR_SUBTLE, font=(self.font_stats_label.cget("family"), 9))

        coords = []
        for t, wpm in history:
            x = padding_x + ((t - min_time) / range_time) * (w - 2 * padding_x)
            # Map points onto the dynamic WPM scale
            y = (h - padding_y) - ((wpm - grid_min) / range_wpm) * (h - 2 * padding_y)
            coords.append((x, y))

        if len(coords) == 1:
            x, y = coords[0]
            canvas.create_oval(x-3, y-3, x+3, y+3, fill=self.COLOR_GOLD, outline="")
        elif len(coords) > 1:
            # Draw line segments
            for i in range(len(coords) - 1):
                canvas.create_line(coords[i][0], coords[i][1], coords[i+1][0], coords[i+1][1], fill=self.COLOR_GOLD, width=3, smooth=True)
                canvas.create_oval(coords[i][0]-2, coords[i][1]-2, coords[i][0]+2, coords[i][1]+2, fill=self.COLOR_GOLD, outline="")
            # Last node
            canvas.create_oval(coords[-1][0]-2, coords[-1][1]-2, coords[-1][0]+2, coords[-1][1]+2, fill=self.COLOR_GOLD, outline="")

if __name__ == "__main__":
    app = AryaKeysApp()
    app.mainloop()
