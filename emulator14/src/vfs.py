"""CSV-backed virtual filesystem; changes live only in memory."""
import base64
import csv
import posixpath


class VFS:
    def __init__(self, filename):
        # None обозначает каталог, байты — содержимое файла.
        self.entries = {"/": None}
        self.cwd = "/"
        with open(filename, encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != ["path", "type", "content"]:
                raise ValueError("ожидаются столбцы path,type,content")
            for row in reader:
                self._load_row(row)
        # Проверяем родителей после загрузки: порядок строк CSV не важен.
        for path in self.entries:
            if path != "/" and self.entries.get(posixpath.dirname(path), 1) is not None:
                raise ValueError(f"нет родительского каталога: {path}")

    def _load_row(self, row):
        if None in row or any(value is None for value in row.values()):
            raise ValueError("неверное число полей CSV")
        path, kind, content = row["path"], row["type"], row["content"]
        if not path or not path.startswith("/") or path != posixpath.normpath(path):
            raise ValueError(f"некорректный путь: {path}")
        if path in self.entries:
            raise ValueError(f"повтор пути: {path}")
        if kind == "dir" and not content:
            self.entries[path] = None
        elif kind == "file":
            try:
                # CSV хранит байты файла в текстовом представлении base64.
                self.entries[path] = base64.b64decode(content, validate=True)
            except ValueError as exc:
                raise ValueError(f"некорректный base64: {path}") from exc
        else:
            raise ValueError(f"неверный тип или содержимое: {path}")

    def resolve(self, path):
        # Приводим относительный путь и элементы . и .. к полному пути.
        return posixpath.normpath(posixpath.join(self.cwd, path))

    def directory(self, path):
        path = self.resolve(path)
        if path not in self.entries:
            raise ValueError(f"путь не найден: {path}")
        if self.entries[path] is not None:
            raise ValueError(f"не каталог: {path}")
        return path

    def ls(self, path):
        path = self.resolve(path)
        if path not in self.entries:
            raise ValueError(f"путь не найден: {path}")
        if self.entries[path] is not None:
            return posixpath.basename(path)
        return "\n".join(sorted(posixpath.basename(p) for p in self.entries
                                if p != path and posixpath.dirname(p) == path))

    def mkdir(self, path):
        path = self.resolve(path)
        if path in self.entries:
            raise ValueError(f"путь уже существует: {path}")
        self.directory(posixpath.dirname(path))
        # Меняем только словарь в памяти, исходный CSV не перезаписываем.
        self.entries[path] = None

    def read(self, path):
        path = self.resolve(path)
        if path not in self.entries:
            raise ValueError(f"файл не найден: {path}")
        data = self.entries[path]
        if data is None:
            raise ValueError(f"это каталог: {path}")
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"файл не является UTF-8: {path}") from exc
