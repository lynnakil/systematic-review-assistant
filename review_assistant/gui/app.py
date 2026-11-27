"""Main window of the Systematic Review Assistant."""
from dataclasses import dataclass, field

import customtkinter as ctk
import pandas as pd

from review_assistant.gui.duplicates_tab import DuplicatesTab
from review_assistant.gui.export_tab import ExportTab
from review_assistant.gui.import_tab import ImportTab

TAB_NAMES = ["Import", "Duplicates", "Agreement", "PRISMA", "Export"]


@dataclass
class SessionState:
    """Data shared by all tabs during one session."""

    papers: pd.DataFrame | None = None        # all imported records
    matches: pd.DataFrame | None = None       # duplicate pairs found
    clean_papers: pd.DataFrame | None = None  # records after removing duplicates
    files_loaded: list[str] = field(default_factory=list)
    duplicates_removed: int = 0                # sure duplicates removed automatically
    review_decisions: list[dict] = field(default_factory=list)  # user's same/different choices


class App(ctk.CTk):
    """The main application window, with one tab per step."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Systematic Review Assistant")
        self.geometry("1000x650")
        self.session = SessionState()

        self.tabs = ctk.CTkTabview(self, command=self.on_tab_change)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=12)

        for name in TAB_NAMES:
            self.tabs.add(name)

        # Each tab gets its own class; the others are placeholders for now
        self.import_tab = ImportTab(self.tabs.tab("Import"), self.session)
        self.duplicates_tab = DuplicatesTab(self.tabs.tab("Duplicates"), self.session)
        self.export_tab = ExportTab(self.tabs.tab("Export"), self.session)
        for name in ["Agreement", "PRISMA"]:
            ctk.CTkLabel(self.tabs.tab(name), text=f"{name} tab: coming soon").pack(pady=40)

        # Bring the window to the front on macOS
        self.lift()
        self.attributes("-topmost", True)
        self.after(500, lambda: self.attributes("-topmost", False))

    def on_tab_change(self) -> None:
        """Refresh a tab's summary when the user opens it."""
        if self.tabs.get() == "Export":
            self.export_tab.refresh()


def main() -> None:
    """Start the app."""
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()