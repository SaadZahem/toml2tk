from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
import tkinter as tk

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib  # type: ignore

from typing import TypeAlias, BinaryIO, Generator

Source: TypeAlias = str | Path | BinaryIO


class IncompatibleSource(TypeError):
    """An error raised if a source is not valid."""


@contextmanager
def resolve_source(source: Source) -> Generator[BinaryIO, None, None]:
    if isinstance(source, BinaryIO):
        yield source
        return

    if type(source) is str:
        file = open(source, "rb")
    elif isinstance(source, Path):
        file = source.open("rb")
    else:
        raise IncompatibleSource("Unsupported sources")

    try:
        yield file
    finally:
        file.close()


class FormBuilder:
    # https://stackoverflow.com/a/47928390
    class EntryWithPlaceholder(tk.Entry):
        def __init__(self, master=None, placeholder="PLACEHOLDER", color="grey"):
            super().__init__(master)

            self.placeholder = placeholder
            self.placeholder_color = color
            self.default_fg_color = self["fg"]

            self.bind("<FocusIn>", self.foc_in)
            self.bind("<FocusOut>", self.foc_out)

            self.put_placeholder()

        def put_placeholder(self):
            self.insert(0, self.placeholder)
            self["fg"] = self.placeholder_color

        def foc_in(self, *args):
            if self["fg"] == self.placeholder_color:
                self.delete("0", "end")
                self["fg"] = self.default_fg_color

        def foc_out(self, *args):
            if not self.get():
                self.put_placeholder()

    def load_form_from(
        self, source: Source, *, master: tk.Misc | None = None
    ) -> tk.Frame:
        if master is None:
            root = master = tk.Tk()
            root.title("toml2tk")
        else:
            root = None

        with resolve_source(source) as fin:
            config = tomllib.load(fin, parse_float=Decimal)

            frame = tk.Frame(master)
            frame.pack(expand=1, fill="both")

            self._load_head(frame, config.get("head"))
            self._load_entries(frame, config.get("entries", []))
            self._load_submit(frame, **config.get("submit", {}))

        try:
            return frame
        finally:
            # run tkinter root created by the form builder
            if root:
                root.mainloop()

    def _load_head(self, master, headcfg: dict | None):
        if headcfg is None:
            return

        if "label" in headcfg:
            tk.Label(
                master,
                text=headcfg["label"],
                justify=headcfg.get("justify", "center"),
            ).pack(
                fill="x",
                side="top",
            )

    def _load_entries(self, master, entries: list[dict]):
        access_dict = {}

        for entry in entries:
            row = tk.Frame(master)
            name = entry.get("name")

            if "label" in entry:
                tk.Label(row, text=entry["label"] + ":").pack(side="left")

            w = self.EntryWithPlaceholder(row, placeholder=entry.get("placeholder", ""))
            w.foc_in()
            w.insert(0, entry.get("default", ""))
            w.foc_out()
            w.pack(side="left", expand=1)
            access_dict[name] = w
            row.pack(side="top", fill="x")

        return access_dict

    def _load_submit(self, master, **kwargs):
        tk.Button(
            master,
            text=kwargs.get("label", ""),
        ).pack(side="top", fill="x", expand=1)
