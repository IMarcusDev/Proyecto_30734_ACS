import re
from pathlib import Path

from fastapi import UploadFile


def secure_filename(filename: str) -> str:
  name = Path(filename).name
  name = re.sub(r'[^A-Za-z0-9_.\-]', '_', name)
  name = name.strip('._')

  return name


class FileService:
  def join_path(self, file_name: str, path: str) -> Path:
    dir = Path(path).resolve()
    file_path = (dir / file_name).resolve()

    # Evita path traversal: el archivo debe quedar dentro del directorio base
    if not file_path.is_relative_to(dir):
      raise ValueError('Invalid filename')

    return file_path

  def save_file(self, file: UploadFile, path: str) -> str:
    file_name = secure_filename(file.filename or '')

    if not file_name:
      raise ValueError('Invalid filename')

    file_path = self.join_path(file_name, path)

    file_path.write_bytes(file.file.read())

    return str(file_path)

  def read_file(self, file_name: str, path: str) -> bytes:
    file_path = self.join_path(file_name, path)

    if not file_path.exists():
      raise FileNotFoundError(f'File not found: {file_name}')

    return file_path.read_bytes()

  def delete_file(self, file_name: str, path: str) -> None:
    file_path = self.join_path(file_name, path)

    if not file_path.exists():
      raise FileNotFoundError(f'File not found: {file_name}')

    file_path.unlink()
