from pathlib import Path

from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


class FileService:
  def join_path(self, file_name: str, path: str) -> Path:
    dir = Path(path)
    return dir / file_name

  def save_file(self, file: FileStorage, path: str) -> str:
    file_name = secure_filename(file.filename or "")

    if not file_name:
      raise ValueError("Invalid filename")

    file_path = self.join_path(file_name, path)

    file.save(file_path)

    return str(file_path)

  def read_file(self, file_name: str, path: str) -> bytes:
    file_path = self.join_path(file_name, path)

    if not file_path.exists():
      raise FileNotFoundError(f"File not found: {file_name}")

    return file_path.read_bytes()

  def delete_file(self, file_name: str, path: str) -> None:
    file_path = self.join_path(file_name, path)

    if not file_path.exists():
      raise FileNotFoundError(f"File not found: {file_name}")

    file_path.unlink()
