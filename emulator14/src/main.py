"""CLI configuration and GUI entry point."""
import argparse
from pathlib import Path
import sys
import tkinter as tk

from src.commands import Shell
from src.gui import ShellWindow
from src.vfs import VFS


def main():
    # Получаем настройки из аргументов командной строки.
    parser = argparse.ArgumentParser(description="Эмулятор оболочки, вариант 14")
    parser.add_argument("--vfs", default="examples/minimal.csv", help="CSV VFS")
    parser.add_argument("--script", help="стартовый скрипт")
    args = parser.parse_args()
    print(f"VFS: {args.vfs}\nСтартовый скрипт: {args.script or '(не задан)'}", flush=True)
    # Сначала проверяем VFS, чтобы не открывать окно с неверными данными.
    try:
        vfs = VFS(args.vfs)
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"Ошибка загрузки VFS: {exc}", file=sys.stderr)
        return 1
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        print(f"Ошибка открытия окна: {exc}", file=sys.stderr)
        return 1
    # Имя файла VFS показывается в заголовке окна и приглашении.
    ShellWindow(root, Shell(vfs), Path(args.vfs).stem, args.script)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
