"""PRISMA tab: enter the counts and show the PRISMA flow diagram inside the app."""
from tkinter import filedialog, messagebox

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from review_assistant.prisma_counts import complete_prisma_counts, prefill_from_session
from review_assistant.reviewer_tools import make_prisma_figure, validate_prisma_counts

FIELDS = {
    "identified": "Records identified (all databases)",
    "duplicates_removed": "Duplicates removed",
    "records_excluded": "Excluded at title/abstract screening",
    "reports_not_retrieved": "Full texts not retrieved",
    "full_text_excluded": "Excluded after reading full text",
}


class PrismaTab:
    """Lets the user check the PRISMA numbers, draws the diagram, and saves it."""

    def __init__(self, parent: ctk.CTkFrame, session) -> None:
        self.session = session
        self.figure = None
        self.canvas: FigureCanvasTkAgg | None = None
        self.entries: dict[str, ctk.CTkEntry] = {}

        # --- Left: the numbers ---
        left = ctk.CTkFrame(parent, width=330)
        left.pack(side="left", fill="y", padx=(10, 5), pady=10)
        ctk.CTkLabel(left, text="PRISMA numbers", font=ctk.CTkFont(size=15, weight="bold")
                     ).pack(anchor="w", padx=12, pady=(12, 8))
        for key, label in FIELDS.items():
            ctk.CTkLabel(left, text=label, anchor="w").pack(fill="x", padx=12)
            entry = ctk.CTkEntry(left, width=120)
            entry.pack(anchor="w", padx=12, pady=(0, 8))
            self.entries[key] = entry

        ctk.CTkLabel(left, text=("Excluded at screening is filled with the papers both reviewers "
                                 "excluded. Change it after you discuss disagreements."),
                     wraplength=290, justify="left", text_color="gray65", font=ctk.CTkFont(size=11)
                     ).pack(fill="x", padx=12, pady=(0, 10))

        ctk.CTkButton(left, text="Fill from this session", fg_color="gray40",
                      command=self.prefill).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(left, text="Draw diagram", command=self.draw).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(left, text="Save diagram (PNG / PDF)", command=self.save).pack(fill="x", padx=12, pady=4)

        # --- Right: the diagram ---
        self.right = ctk.CTkFrame(parent)
        self.right.pack(side="left", fill="both", expand=True, padx=(5, 10), pady=10)
        self.placeholder = ctk.CTkLabel(self.right, text="Click Draw diagram to see the PRISMA flow here.",
                                        text_color="gray60")
        self.placeholder.pack(expand=True)

    def on_open(self) -> None:
        """Called when the user opens this tab: fill the numbers the first time."""
        if all(not entry.get() for entry in self.entries.values()):
            self.prefill()

    def prefill(self) -> None:
        """Put the numbers the app already knows into the boxes."""
        values = prefill_from_session(self.session.papers, self.session.clean_papers,
                                      self.session.screening_decisions)
        for key, value in values.items():
            self.entries[key].delete(0, "end")
            self.entries[key].insert(0, str(value))

    def read_counts(self) -> dict | None:
        """Read the boxes, work out the other counts and check they add up."""
        numbers = {}
        for key, label in FIELDS.items():
            text = self.entries[key].get().strip()
            if not text.isdigit():
                messagebox.showerror("Check the numbers", f"'{label}' must be a whole number (0 or more).")
                return None
            numbers[key] = int(text)
        counts = complete_prisma_counts(**numbers)
        try:
            return validate_prisma_counts(counts)
        except ValueError as problem:
            messagebox.showerror("The numbers don't add up",
                                 f"{problem}.\n\nFor example, you can't exclude more papers than were screened.")
            return None

    def draw(self) -> None:
        """Draw the diagram inside the app with Member 2's make_prisma_figure."""
        counts = self.read_counts()
        if counts is None:
            return
        self.session.prisma_counts = counts
        self.figure = make_prisma_figure(counts)

        self.placeholder.pack_forget()
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.right)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def save(self) -> None:
        """Save the current diagram as a PNG or PDF file."""
        if self.figure is None:
            messagebox.showinfo("No diagram yet", "Click Draw diagram first.")
            return
        path = filedialog.asksaveasfilename(title="Save PRISMA diagram", defaultextension=".png",
                                            initialfile="prisma_diagram.png",
                                            filetypes=[("PNG image", "*.png"), ("PDF file", "*.pdf")])
        if not path:
            return
        try:
            self.figure.savefig(path, dpi=200, bbox_inches="tight")
        except OSError as error:
            messagebox.showerror("Could not save", str(error))
            return
        messagebox.showinfo("Saved", f"PRISMA diagram saved to:\n{path}")