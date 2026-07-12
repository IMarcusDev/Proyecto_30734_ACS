from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.models.document import Document


class DocumentRepository:
  def __init__(self, db: Session):
    self.db = db

  def create(self, filename: str, sha256: str, user_id: int) -> Document:
    document = Document(
      filename=filename,
      sha256=sha256,
      user_id=user_id,
      uploaded_at=datetime.now(timezone.utc)
    )

    self.db.add(document)
    self.db.commit()
    self.db.refresh(document)

    return document

  def get_by_id(self, document_id: int) -> Document | None:
    return (
      self.db.query(Document)
      .filter(Document.id == document_id)
      .first()
    )

  def get_by_filename(self, filename: str) -> Document | None:
    return (
      self.db.query(Document)
      .filter(Document.filename == filename)
      .first()
    )

  def list_by_user(self, user_id: int) -> list[Document]:
    return (
      self.db.query(Document)
      .filter(Document.user_id == user_id)
      .order_by(Document.uploaded_at.desc())
      .all()
    )

  def mark_signed(
    self, document: Document, certificate_serial: str, sha256: str | None = None
  ) -> Document:
    document.signed_at = datetime.now(timezone.utc)
    document.certificate_serial = certificate_serial

    # El sello visual modifica el PDF: el hash registrado debe ser el firmado
    if sha256 is not None:
      document.sha256 = sha256

    self.db.commit()
    self.db.refresh(document)

    return document

  def delete(self, document: Document) -> None:
    self.db.delete(document)
    self.db.commit()
