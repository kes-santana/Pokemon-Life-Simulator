# InstinctCompileError, InstinctRunTimeError, LoadError (todos con numero de linea) y lo usamos los dos 
from pathlib import Path

class LoadError(Exception):
    """error al cargar un .te, .ob o .map. lo captura, lo manda
    al log y sigue con los demás archivos."""
    
    def __init__(self, message: str, path: Path | str | None = None, line: int | None = None):
        super().__init__(message)
        self.message = message
        self.path = path
        self.line = line

    def __str__(self) -> str:
        where = getattr(self.path, "name", self.path) or ""
        if self.line is not None:
            where += f":{self.line}"
        return f"{where}: {self.message}" if where else self.message

class InstinctCompileError(LoadError):
    """error de compilación de un .ins (sintaxis, etiquetas, nombres
    desconocidos, aridad...). lo lanza el compilador"""

    def __init__(self, message: str, line: int | None = None, path: Path | str | None = None):
        super().__init__(message, path, line)


class InstinctRuntimeError(Exception):
    """error en tiempo de ejecución (división por cero, variable sin asignar,
    dx/dy fuera de {-1, 0, 1}, mezcla de tipos...)  y se produce mientras la
    criatura ejecuta su programa; la simulación la mata y lo manda al log."""

    def __init__(self, message: str, line: int | None = None):
        super().__init__(message)
        self.message = message
        self.line = line

    def __str__(self) -> str:
        return f"línea {self.line}: {self.message}" if self.line is not None else self.message