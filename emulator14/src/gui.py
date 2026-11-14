"""Graphical shell and startup script execution."""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText


class ShellWindow:
    def __init__(self, root, shell, vfs_name, script=None):
        self.root, self.shell, self.vfs_name = root, shell, vfs_name
        root.title(f"Эмулятор оболочки — {vfs_name}")
        root.geometry("760x460")
        self.output = ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED)
        self.output.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        row = tk.Frame(root)
        row.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.prompt = tk.Label(row)
        self.prompt.pack(side=tk.LEFT)
        self.entry = tk.Entry(row)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        # Enter отправляет введённую команду на выполнение.
        self.entry.bind("<Return>", self.submit)
        self.entry.focus_set()
        self.update_prompt()
        # Сценарий запускается после создания элементов окна.
        if script:
            root.after_idle(lambda: self.run_script(script))

    def update_prompt(self):
        self.prompt.config(text=f"{self.vfs_name}:{self.shell.vfs.cwd}$ ")

    def write(self, text):
        # История доступна для изменения только во время записи.
        self.output.configure(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.configure(state=tk.DISABLED)
        self.output.see(tk.END)

    def run_line(self, line):
        # Ручной ввод и строки сценария проходят один обработчик.
        self.write(f"{self.vfs_name}:{self.shell.vfs.cwd}$ {line}")
        message, close, clear = self.shell.execute(line)
        if clear:
            self.output.configure(state=tk.NORMAL)
            self.output.delete("1.0", tk.END)
            self.output.configure(state=tk.DISABLED)
        if message:
            self.write(message)
        self.update_prompt()
        if close:
            self.root.destroy()
        return close

    def submit(self, event=None):
        line = self.entry.get()
        self.entry.delete(0, tk.END)
        if line.strip():
            self.run_line(line)

    def run_script(self, filename):
        try:
            with open(filename, encoding="utf-8") as stream:
                lines = list(stream)
        except (OSError, UnicodeError) as exc:
            self.write(f"Ошибка чтения стартового скрипта: {exc}")
            return
        for number, line in enumerate(lines, 1):
            line = line.strip()
            # В сценариях пропускаем пустые строки и комментарии Python.
            if not line or line.startswith("#"):
                continue
            if self.run_line(line):
                return
