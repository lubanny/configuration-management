"""Command dispatcher for the shell emulator."""
import platform

from src.parser import parse_command


class Shell:
    def __init__(self, vfs):
        self.vfs = vfs

    def execute(self, line):
        """Вернуть текст ответа, признак выхода и признак очистки окна."""
        command, args = parse_command(line)
        if not command:
            return "", False, False
        try:
            result = self._dispatch(command, args)
            return result
        except ValueError as exc:
            # Ошибка команды выводится в окне и не завершает работу.
            return f"Ошибка: {exc}", False, False

    def _dispatch(self, command, args):
        # Эти команды не принимают пути и другие аргументы.
        if command in ("exit", "clear", "uname"):
            if args:
                raise ValueError(f"{command} не принимает аргументы")
            if command == "exit":
                return "Завершение работы.", True, False
            if command == "clear":
                return "", False, True
            return platform.system(), False, False
        if command not in ("ls", "cd", "mkdir", "rev"):
            raise ValueError(f"неизвестная команда '{command}'")
        if len(args) > 1 or (args and args[0].startswith("-")):
            raise ValueError(f"{command}: ожидается один путь без флагов")
        if command in ("mkdir", "rev") and not args:
            raise ValueError(f"{command}: укажите путь")
        # По умолчанию cd ведёт в корень, а ls показывает текущий каталог.
        path = args[0] if args else "/" if command == "cd" else "."
        if command == "ls":
            output = self.vfs.ls(path)
        elif command == "cd":
            self.vfs.cwd = self.vfs.directory(path)
            output = ""
        elif command == "mkdir":
            self.vfs.mkdir(path)
            output = ""
        else:
            content = self.vfs.read(path)
            # rev переворачивает каждую строку отдельно.
            output = "\n".join(line[::-1] for line in content.splitlines())
        return output, False, False
