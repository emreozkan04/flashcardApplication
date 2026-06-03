import random
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from typing import Dict, List, Optional

from database import DatabaseManager, Flashcard
from importer import SpreadsheetImporter
from LoginWindow import LoginWindow  # Import the new separated window

class FlashcardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()  # Hide the main window until login is complete
        
        self.db = DatabaseManager()
        self.current_user_id = None
        
        # Instantiate the detached login window
        self.login_window = LoginWindow(self, self.db, self._on_login_success)

    def _on_login_success(self, user_id: int):
        self.current_user_id = user_id
        self.login_window.destroy()
        self._init_main_app()

    def _init_main_app(self):
        self.deiconify()  # Reveal the main window
        self.title("Flashcard Vocabulary App")
        self.geometry("1240x780")
        self.minsize(1100, 720)
        self.configure(bg="#f4f7fb")

        self.colors = {
            "bg": "#f4f7fb", "sidebar": "#ffffff", "sidebar_border": "#e5e7eb",
            "sidebar_hover": "#eff6ff", "sidebar_active": "#dbeafe", "card": "#ffffff",
            "card_border": "#dbe2ea", "primary": "#2563eb", "primary_dark": "#1d4ed8",
            "success": "#16a34a", "danger": "#dc2626", "warning": "#d97706",
            "text": "#111827", "muted": "#6b7280", "soft": "#f8fafc",
        }

        # --- ONLY KEEP ONE COPY OF THIS BLOCK ---
        self.flashcards: List[Flashcard] = self.db.get_user_cards(self.current_user_id)
        self.filtered_cards: List[Flashcard] = list(self.flashcards)
        self.current_card_index = 0
        self.show_answer = False

        self._build_styles()
        self._build_layout()
        self._build_sidebar()
        self._build_header()
        self._build_pages()

        self.show_page("dashboard")
        self.refresh_all()
        
    def _build_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel", background=self.colors["bg"], foreground=self.colors["text"], font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=self.colors["bg"], foreground=self.colors["text"], font=("Segoe UI", 22, "bold"))
        style.configure("SubTitle.TLabel", background=self.colors["bg"], foreground=self.colors["muted"], font=("Segoe UI", 10))
        style.configure("Section.TLabel", background=self.colors["card"], foreground=self.colors["text"], font=("Segoe UI", 14, "bold"))
        
        for btn_style, color, active in [("Primary", "primary", "primary_dark"), ("Success", "success", "#15803d"), ("Danger", "danger", "#b91c1c")]:
            style.configure(f"{btn_style}.TButton", background=self.colors[color], foreground="white", font=("Segoe UI", 10, "bold"), padding=(12, 10), borderwidth=0, relief="flat")
            style.map(f"{btn_style}.TButton", background=[("active", self.colors.get(active, active))])

        style.configure("TEntry", padding=8, relief="flat", fieldbackground=self.colors["card"], foreground=self.colors["text"], bordercolor=self.colors["card_border"])
        
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=30, background=self.colors["card"], fieldbackground=self.colors["card"], foreground=self.colors["text"], bordercolor=self.colors["card_border"])
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background=self.colors["soft"], foreground=self.colors["text"], padding=8)
        style.map("Treeview", background=[("selected", self.colors["primary"])], foreground=[("selected", "white")])
        style.configure("TCombobox", padding=8, fieldbackground=self.colors["card"], background=self.colors["card"], foreground=self.colors["text"])

    def _build_layout(self):
        self.sidebar = tk.Frame(self, bg=self.colors["sidebar"], width=260, highlightbackground=self.colors["sidebar_border"], highlightthickness=1)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.main = tk.Frame(self, bg=self.colors["bg"])
        self.main.pack(side="right", fill="both", expand=True)

    def _build_sidebar(self):
        top = tk.Frame(self.sidebar, bg=self.colors["sidebar"], pady=22)
        top.pack(fill="x")
        tk.Label(top, text="FLASHCARD\nVOCAB", bg=self.colors["sidebar"], fg=self.colors["text"], font=("Segoe UI", 20, "bold"), justify="left").pack(anchor="w", padx=20)
        tk.Label(top, text="Learn vocabulary with clean flashcards", bg=self.colors["sidebar"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", padx=20, pady=(6, 0))

        nav = tk.Frame(self.sidebar, bg=self.colors["sidebar"])
        nav.pack(fill="both", expand=True, padx=12, pady=(10, 18))
        self.nav_buttons: Dict[str, tk.Button] = {}
        
        items = [("Dashboard", "dashboard"), ("Study", "study"), ("Add Word", "add"), ("Word List", "list"), ("Statistics", "stats"), ("Settings", "settings")]
        for label, page in items:
            btn = tk.Button(
                nav, text=label, command=lambda p=page: self.show_page(p), bg=self.colors["sidebar"], fg=self.colors["text"],
                activebackground=self.colors["sidebar_hover"], activeforeground=self.colors["primary"], relief="solid", bd=1,
                highlightthickness=0, padx=14, pady=14, anchor="w", font=("Segoe UI", 11, "bold"), cursor="hand2"
            )
            btn.pack(fill="x", pady=6)
            self.nav_buttons[page] = btn

        footer = tk.Frame(self.sidebar, bg=self.colors["sidebar"], pady=8)
        footer.pack(fill="x", side="bottom")
        self.status_label = tk.Label(footer, text="Ready", bg=self.colors["sidebar"], fg=self.colors["primary"], font=("Segoe UI", 10, "bold"))
        self.status_label.pack(anchor="w", padx=20)

    def _build_header(self):
        self.header = tk.Frame(self.main, bg=self.colors["bg"], padx=24, pady=18)
        self.header.pack(fill="x")
        left = tk.Frame(self.header, bg=self.colors["bg"])
        left.pack(side="left", fill="x", expand=True)
        self.title_label = ttk.Label(left, text="Dashboard", style="Title.TLabel")
        self.title_label.pack(anchor="w")
        self.subtitle_label = ttk.Label(left, text="", style="SubTitle.TLabel")
        self.subtitle_label.pack(anchor="w", pady=(4, 0))

        right = tk.Frame(self.header, bg=self.colors["bg"])
        right.pack(side="right")
        self.search_var = tk.StringVar()
        ttk.Entry(right, textvariable=self.search_var, width=30).grid(row=0, column=0, padx=(0, 8))
        ttk.Button(right, text="Search", style="Primary.TButton", command=self.search_cards).grid(row=0, column=1)

    def _build_pages(self):
        self.page_container = tk.Frame(self.main, bg=self.colors["bg"], padx=24, pady=8)
        self.page_container.pack(fill="both", expand=True)
        self.pages: Dict[str, tk.Frame] = {}
        for name in ["dashboard", "study", "add", "list", "stats", "settings"]:
            frame = tk.Frame(self.page_container, bg=self.colors["bg"])
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.pages[name] = frame

        self._build_dashboard_page()
        self._build_study_page()
        self._build_add_page()
        self._build_list_page()
        self._build_stats_page()
        self._build_settings_page()

    def _clear(self, frame: tk.Frame):
        for widget in frame.winfo_children(): widget.destroy()

    def _card(self, parent, title: str, add_top_line: bool = True):
        outer = tk.Frame(parent, bg=self.colors["card"], highlightbackground=self.colors["card_border"], highlightthickness=1)
        if add_top_line: tk.Frame(outer, bg=self.colors["primary"], height=4).pack(fill="x", side="top")
        head = tk.Frame(outer, bg=self.colors["card"])
        head.pack(fill="x", padx=20, pady=(16, 8))
        tk.Label(head, text=title, bg=self.colors["card"], fg=self.colors["text"], font=("Segoe UI", 14, "bold")).pack(anchor="w")
        return outer

    def _metric_card(self, parent, title: str, value: str, col: int):
        card = tk.Frame(parent, bg=self.colors["card"], highlightbackground=self.colors["card_border"], highlightthickness=1)
        card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 12, 0), ipadx=4, ipady=4)
        parent.grid_columnconfigure(col, weight=1)
        tk.Label(card, text=title, bg=self.colors["card"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=(14, 0))
        tk.Label(card, text=value, bg=self.colors["card"], fg=self.colors["text"], font=("Segoe UI", 24, "bold")).pack(anchor="w", padx=18, pady=(4, 16))

    def set_status(self, message: str):
        self.status_label.config(text=message)

    def show_page(self, page_name: str):
        for frame in self.pages.values(): frame.lower()
        self.pages[page_name].lift()
        titles = {
            "dashboard": ("Dashboard", "Overview of your vocabulary workspace."),
            "study": ("Study Mode", "Flip cards and test your memory."),
            "add": ("Add New Word", "Create a new vocabulary flashcard."),
            "list": ("Word List", "Browse all saved flashcards."),
            "stats": ("Statistics", "Track your learning progress."),
            "settings": ("Settings", "Customize the look and behavior of the app."),
        }
        self.title_label.config(text=titles[page_name][0])
        self.subtitle_label.config(text=titles[page_name][1])
        
        for name, button in self.nav_buttons.items():
            if name == page_name:
                button.configure(bg=self.colors["sidebar_active"], fg=self.colors["primary"], activebackground=self.colors["sidebar_active"], activeforeground=self.colors["primary"])
            else:
                button.configure(bg=self.colors["sidebar"], fg=self.colors["text"], activebackground=self.colors["sidebar_hover"], activeforeground=self.colors["primary"])
        self.set_status(f"Opened {titles[page_name][0]}")

    def _build_dashboard_page(self):
        frame = self.pages["dashboard"]
        self._clear(frame)
        top = tk.Frame(frame, bg=self.colors["bg"])
        top.pack(fill="x", pady=(0, 16))
        self._metric_card(top, "Total Cards", str(len(self.flashcards)), 0)
        self._metric_card(top, "Favorites", str(sum(1 for c in self.flashcards if c.favorite)), 1)
        self._metric_card(top, "Study Deck", str(len(self.filtered_cards)), 2)

        quick = self._card(frame, "Quick Actions")
        quick.pack(fill="x", pady=(0, 16))
        actions = tk.Frame(quick, bg=self.colors["card"])
        actions.pack(fill="x", padx=20, pady=(0, 18))
        ttk.Button(actions, text="Start Studying", style="Primary.TButton", command=lambda: self.show_page("study")).pack(side="left", padx=(0, 10))
        ttk.Button(actions, text="Add Word", style="Success.TButton", command=lambda: self.show_page("add")).pack(side="left", padx=(0, 10))
        ttk.Button(actions, text="Open Word List", style="Primary.TButton", command=lambda: self.show_page("list")).pack(side="left")

        recent = self._card(frame, "Recent Words")
        recent.pack(fill="both", expand=True)
        self.recent_list = tk.Listbox(recent, font=("Segoe UI", 11), activestyle="none", relief="flat", bd=0, highlightthickness=0, selectbackground=self.colors["sidebar_active"], selectforeground=self.colors["primary"], bg=self.colors["card"], fg=self.colors["text"])
        self.recent_list.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def _build_study_page(self):
        frame = self.pages["study"]
        self._clear(frame)
        card = self._card(frame, "Flashcard Study")
        card.pack(fill="both", expand=True)

        controls = tk.Frame(card, bg=self.colors["card"])
        controls.pack(fill="x", padx=20, pady=(0, 10))
        ttk.Button(controls, text="Previous", style="Primary.TButton", command=self.prev_card).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Flip Card", style="Success.TButton", command=self.flip_card).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Next", style="Primary.TButton", command=self.next_card).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Shuffle", style="Primary.TButton", command=self.shuffle_cards).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Toggle Favorite", style="Danger.TButton", command=self.toggle_favorite_current).pack(side="left")

        # The restored study count label
        self.study_count_label = tk.Label(card, text="0 / 0", bg=self.colors["card"], fg=self.colors["muted"], font=("Segoe UI", 10))
        self.study_count_label.pack(anchor="e", padx=20, pady=(0, 10))

        # The card box with the dark mode fix (self.colors["soft"])
        self.card_box = tk.Frame(card, bg=self.colors["soft"], highlightbackground=self.colors["card_border"], highlightthickness=1)
        self.card_box.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        self.card_word = tk.Label(self.card_box, text="Word", bg=self.colors["soft"], fg=self.colors["text"], font=("Segoe UI", 30, "bold"))
        self.card_word.pack(pady=(70, 18))
        
        self.card_meaning = tk.Label(self.card_box, text="Click Flip Card to see the meaning", bg=self.colors["soft"], fg=self.colors["muted"], font=("Segoe UI", 15), wraplength=760, justify="center")
        self.card_meaning.pack(pady=(0, 24), padx=50)
        
        self.card_example = tk.Label(self.card_box, text="", bg=self.colors["soft"], fg=self.colors["muted"], font=("Segoe UI", 11, "italic"), wraplength=760, justify="center")
        self.card_example.pack(padx=50)
    def update_study_view(self):
        if not self.filtered_cards:
            self.card_word.config(text="No cards available")
            self.card_meaning.config(text="Please add words first.")
            self.card_example.config(text="")
            self.study_count_label.config(text="0 / 0")
            return
        card = self.filtered_cards[self.current_card_index]
        self.study_count_label.config(text=f"{self.current_card_index + 1} / {len(self.filtered_cards)}")
        self.card_word.config(text=card.word)

        if self.show_answer:
            pos = f"\nPart of Speech: {card.part_of_speech}" if card.part_of_speech else ""
            self.card_meaning.config(text=f"Meaning: {card.meaning}{pos}")
            self.card_example.config(text=f"Example: {card.example}" if card.example else "")
        else:
            self.card_meaning.config(text="Click Flip Card to see the meaning")
            self.card_example.config(text="")

    def flip_card(self): self.show_answer = not self.show_answer; self.update_study_view()
    def next_card(self):
        if self.filtered_cards:
            self.current_card_index = (self.current_card_index + 1) % len(self.filtered_cards)
            self.show_answer = False; self.update_study_view()
    def prev_card(self):
        if self.filtered_cards:
            self.current_card_index = (self.current_card_index - 1) % len(self.filtered_cards)
            self.show_answer = False; self.update_study_view()
    def shuffle_cards(self):
        if self.filtered_cards:
            random.shuffle(self.filtered_cards)
            self.current_card_index = 0
            self.show_answer = False; self.update_study_view()
            self.set_status("Cards shuffled")

    def toggle_favorite_current(self):
        if not self.filtered_cards: return
        card = self.filtered_cards[self.current_card_index]
        card.favorite = not card.favorite
        self.db.toggle_favorite(card.id, card.favorite)
        self.refresh_all()
        self.set_status(f"{'Added to' if card.favorite else 'Removed from'} favorites")

    def _build_add_page(self):
        frame = self.pages["add"]
        self._clear(frame)
        card = self._card(frame, "Add a New Flashcard")
        card.pack(fill="both", expand=True)
        form = tk.Frame(card, bg=self.colors["card"])
        form.pack(fill="both", expand=True, padx=20, pady=20)

        self.word_var, self.meaning_var, self.example_var, self.pos_var = tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar()
        for i, (lbl, var) in enumerate([("Word", self.word_var), ("Meaning", self.meaning_var), ("Example", self.example_var), ("Part of Speech", self.pos_var)]):
            tk.Label(form, text=lbl, bg=self.colors["card"], fg=self.colors["text"], font=("Segoe UI", 11, "bold")).grid(row=i, column=0, sticky="w", pady=10, padx=(0, 16))
            ttk.Entry(form, textvariable=var, width=50).grid(row=i, column=1, sticky="ew", pady=10)

        buttons = tk.Frame(form, bg=self.colors["card"])
        buttons.grid(row=4, column=0, columnspan=2, sticky="w", pady=(18, 0))
        ttk.Button(buttons, text="Save Word", style="Success.TButton", command=self.add_flashcard).pack(side="left", padx=(0, 10))
        ttk.Button(buttons, text="Clear", style="Primary.TButton", command=self.clear_form).pack(side="left")
        form.grid_columnconfigure(1, weight=1)

    def clear_form(self):
        for var in (self.word_var, self.meaning_var, self.example_var, self.pos_var): var.set("")
        self.set_status("Form cleared")

    def add_flashcard(self):
        word, meaning, example, pos = self.word_var.get().strip(), self.meaning_var.get().strip(), self.example_var.get().strip(), self.pos_var.get().strip()
        
        if not word or not meaning:
            messagebox.showwarning("Validation Error", "Word and Meaning fields cannot be empty.")
            return
        if len(word) > 100 or len(meaning) > 255:
            messagebox.showwarning("Validation Error", "Word or Meaning exceeds character limit.")
            return

        card = Flashcard(id=0, word=word, meaning=meaning, example=example, part_of_speech=pos)
        card.id = self.db.insert_flashcard(self.current_user_id, card)
        self.flashcards.append(card)
        self.refresh_all()
        self.clear_form()
        self.set_status(f"Saved: {word}")
        messagebox.showinfo("Success", f'Flashcard "{word}" added successfully!')

    def _build_list_page(self):
        frame = self.pages["list"]
        self._clear(frame)
        card = self._card(frame, "Saved Words")
        card.pack(fill="both", expand=True)

        controls = tk.Frame(card, bg=self.colors["card"])
        controls.pack(fill="x", padx=20, pady=(0, 12))
        self.filter_var = tk.StringVar(value="All")
        ttk.Combobox(controls, textvariable=self.filter_var, values=["All", "Favorites"], state="readonly", width=16).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Apply Filter", style="Primary.TButton", command=self.apply_filter).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Delete Selected", style="Danger.TButton", command=self.delete_selected).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Toggle Favorite", style="Success.TButton", command=self.toggle_selected_favorite).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Import CSV", style="Primary.TButton", command=self.import_from_csv).pack(side="left")

        table_frame = tk.Frame(card, bg=self.colors["card"])
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        cols = ("id", "word", "meaning", "pos", "favorite")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")
        for col, txt, width, anchor in [("id", "ID", 70, "center"), ("word", "Word", 220, "w"), ("meaning", "Meaning", 360, "w"), ("pos", "Part of Speech", 160, "w"), ("favorite", "Favorite", 90, "center")]:
            self.tree.heading(col, text=txt); self.tree.column(col, width=width, anchor=anchor)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", self.open_selected_in_study)

    def import_from_csv(self):
        filepath = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if filepath:
            try:
                new_data = SpreadsheetImporter.import_csv(filepath)
                count = 0
                for item in new_data:
                    if not item['word'] or not item['meaning']:
                        continue
                    card = Flashcard(id=0, word=item['word'], meaning=item['meaning'], example=item['example'], part_of_speech=item['part_of_speech'])
                    card.id = self.db.insert_flashcard(self.current_user_id, card)
                    self.flashcards.append(card)
                    count += 1
                self.refresh_all()
                messagebox.showinfo("Success", f"Imported {count} cards successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to read file: {e}")

    def apply_filter(self):
        mode = self.filter_var.get()
        cards = [c for c in self.flashcards if c.favorite] if mode == "Favorites" else list(self.flashcards)
        self.populate_tree(cards)
        self.set_status(f"Filter applied: {mode}")

    def get_selected_id(self) -> Optional[int]:
        selected = self.tree.selection()
        return int(self.tree.item(selected[0], "values")[0]) if selected and self.tree.item(selected[0], "values") else None

    def delete_selected(self):
        card_id = self.get_selected_id()
        if card_id is None:
            messagebox.showwarning("No Selection", "Please select a card first.")
            return
        card = next((c for c in self.flashcards if c.id == card_id), None)
        if card and messagebox.askyesno("Confirm Delete", f'Delete "{card.word}"?'):
            self.db._execute("DELETE FROM flashcards WHERE id = ?", (card_id,))
            self.flashcards = [c for c in self.flashcards if c.id != card_id]
            self.refresh_all()
            self.set_status(f"Deleted: {card.word}")

    def toggle_selected_favorite(self):
        card_id = self.get_selected_id()
        if card_id is None: return
        card = next((c for c in self.flashcards if c.id == card_id), None)
        if card:
            card.favorite = not card.favorite
            self.db.toggle_favorite(card.id, card.favorite)
            self.refresh_all()
            self.set_status(f"{'Added' if card.favorite else 'Removed'} favorite: {card.word}")

    def open_selected_in_study(self, event=None):
        card_id = self.get_selected_id()
        if card_id is None: return
        idx = next((i for i, c in enumerate(self.filtered_cards) if c.id == card_id), None)
        if idx is None:
            self.filtered_cards = list(self.flashcards)
            idx = next((i for i, c in enumerate(self.filtered_cards) if c.id == card_id), 0)
        self.current_card_index = idx
        self.show_answer = False
        self.show_page("study")
        self.update_study_view()

    def populate_tree(self, cards: Optional[List[Flashcard]] = None):
        for item in self.tree.get_children(): self.tree.delete(item)
        for card in (self.flashcards if cards is None else cards):
            self.tree.insert("", "end", values=(card.id, card.word, card.meaning, card.part_of_speech, "Yes" if card.favorite else "No"))

    def _build_stats_page(self):
        frame = self.pages["stats"]
        self._clear(frame)
        card = self._card(frame, "Progress Overview")
        card.pack(fill="both", expand=True)
        self.stats_text = tk.Text(card, height=20, wrap="word", font=("Segoe UI", 11), relief="flat", bd=0, padx=16, pady=16)
        self.stats_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.stats_text.configure(state="disabled")

    def update_stats(self):
        text = (
            f"Total cards: {len(self.flashcards)}\n"
            f"Favorite cards: {sum(1 for c in self.flashcards if c.favorite)}\n"
            f"Cards with example sentences: {sum(1 for c in self.flashcards if c.example)}\n"
            f"Cards with part of speech: {sum(1 for c in self.flashcards if c.part_of_speech)}\n\n"
            f"Study tips:\n• Review 10–15 cards daily\n• Use flip mode before checking meaning\n• Mark hard words as favorites\n• Add examples for better memory\n"
        )
        self.stats_text.configure(state="normal")
        self.stats_text.delete("1.0", tk.END)
        self.stats_text.insert(tk.END, text)
        self.stats_text.configure(state="disabled")

    def _build_settings_page(self):
        frame = self.pages["settings"]
        self._clear(frame)
        card = self._card(frame, "Settings")
        card.pack(fill="both", expand=True)
        inner = tk.Frame(card, bg=self.colors["card"])
        inner.pack(fill="x", padx=20, pady=20)
        tk.Label(inner, text="Theme", bg=self.colors["card"], fg=self.colors["text"], font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", pady=10)
        self.theme_var = tk.StringVar(value="Light")
        ttk.Combobox(inner, textvariable=self.theme_var, values=["Light", "Dark"], state="readonly", width=18).grid(row=0, column=1, sticky="w", pady=10)
        ttk.Button(inner, text="Apply Theme", style="Primary.TButton", command=self.apply_theme).grid(row=1, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def apply_theme(self):
        # 1. Update the color dictionary
        if self.theme_var.get() == "Dark":
            self.colors.update({
                "bg": "#0f172a", "card": "#111827", "card_border": "#334155", 
                "text": "#f8fafc", "muted": "#cbd5e1", "sidebar": "#111827", 
                "sidebar_border": "#334155", "soft": "#0b1120"
            })
        else:
            self.colors.update({
                "bg": "#f4f7fb", "card": "#ffffff", "card_border": "#dbe2ea", 
                "text": "#111827", "muted": "#6b7280", "sidebar": "#ffffff", 
                "sidebar_border": "#e5e7eb", "soft": "#f8fafc"
            })
            
        self.configure(bg=self.colors["bg"])

        # 2. Re-apply the ttk styles so Buttons and Entries get the new colors
        self._build_styles()
        
        # 3. Destroy current UI widgets
        for widget in self.winfo_children():
            # Don't destroy the Toplevel login window if it somehow still exists
            if not isinstance(widget, tk.Toplevel):
                widget.destroy()

        # 4. Rebuild the UI from scratch using the new colors
        self._build_layout()
        self._build_sidebar()
        self._build_header()
        self._build_pages()

        # 5. Restore the state
        self.refresh_all()
        self.show_page("settings") # Keep the user on the settings page
        self.set_status(f"Theme applied: {self.theme_var.get()}")

    def search_cards(self):
        query = self.search_var.get().strip().lower()
        self.filtered_cards = [c for c in self.flashcards if query in c.word.lower() or query in c.meaning.lower() or query in c.example.lower() or query in c.part_of_speech.lower()] if query else list(self.flashcards)
        self.current_card_index = 0
        self.show_answer = False
        self.show_page("study")
        self.update_study_view()
        self.set_status(f"Search results: {len(self.filtered_cards)} card(s)")

    def refresh_all(self):
        self.filtered_cards = list(self.flashcards)
        if self.current_card_index >= len(self.filtered_cards): self.current_card_index = 0
        self.update_study_view()
        self.populate_tree(self.flashcards)
        self.update_dashboard()
        self.update_stats()

    def update_dashboard(self):
        if hasattr(self, "recent_list"):
            self.recent_list.delete(0, tk.END)
            for card in self.flashcards[-8:][::-1]:
                self.recent_list.insert(tk.END, f"{card.word} - {card.meaning}{' ★' if card.favorite else ''}")

if __name__ == "__main__":
    app = FlashcardApp()
    app.mainloop()