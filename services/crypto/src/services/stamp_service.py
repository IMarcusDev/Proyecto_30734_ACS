import io

from pypdf import PdfReader, PdfWriter
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

# Relación alto/ancho del sello. El marcador de posición del frontend
# (PdfStampPlacer.vue) usa el mismo valor: si cambia aquí, cambia allá.
STAMP_ASPECT_RATIO = 0.32

# Fracción mínima/máxima del ancho de página que puede ocupar el sello
MIN_WIDTH_FRACTION = 0.15
MAX_WIDTH_FRACTION = 0.8

TITLE = 'Firmado electrónicamente por:'
FOOTER = 'Validar únicamente en el portal de verificación'


class StampService:
  """Incrusta el sello visual de firma (QR + datos del firmante) en un PDF.

  El sello replica el formato FIRMAEC: QR a la izquierda (enlaza al portal
  público /verificar/{id}) y a la derecha el nombre del firmante. Se dibuja
  como overlay vectorial sobre la página elegida.
  """

  def stamp_pdf(
    self,
    content: bytes,
    page: int,
    x: float,
    y: float,
    width: float,
    signer_name: str,
    verify_url: str,
  ) -> bytes:
    """Devuelve el PDF con el sello incrustado.

    `x`, `y` y `width` vienen normalizados (0..1) respecto a la página:
    (x, y) es la esquina superior izquierda del sello medida desde la
    esquina superior izquierda de la página (convención de pantalla).
    """
    try:
      reader = PdfReader(io.BytesIO(content))

      if reader.is_encrypted:
        raise ValueError('El PDF está cifrado y no admite sello visual')

      total_pages = len(reader.pages)

    except ValueError:
      raise

    except Exception:
      raise ValueError('El archivo no es un PDF válido; no se puede incrustar el sello')

    if not 0 <= page < total_pages:
      raise ValueError(f'Página {page + 1} fuera de rango: el PDF tiene {total_pages} página(s)')

    target = reader.pages[page]
    page_w = float(target.mediabox.width)
    page_h = float(target.mediabox.height)

    width = min(max(width, MIN_WIDTH_FRACTION), MAX_WIDTH_FRACTION)
    stamp_w = width * page_w
    stamp_h = stamp_w * STAMP_ASPECT_RATIO

    # De coordenadas de pantalla (origen arriba-izquierda) a PDF (abajo-izquierda),
    # manteniendo el sello dentro de la página
    stamp_x = min(max(x * page_w, 0), page_w - stamp_w)
    stamp_y = min(max(page_h - y * page_h - stamp_h, 0), page_h - stamp_h)

    overlay = self._build_overlay(
      page_w, page_h, stamp_x, stamp_y, stamp_w, stamp_h, signer_name, verify_url
    )

    writer = PdfWriter(clone_from=reader)
    writer.pages[page].merge_page(overlay.pages[0])

    output = io.BytesIO()
    writer.write(output)

    return output.getvalue()

  def _build_overlay(
    self,
    page_w: float,
    page_h: float,
    x: float,
    y: float,
    w: float,
    h: float,
    signer_name: str,
    verify_url: str,
  ) -> PdfReader:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(page_w, page_h))

    # QR a la izquierda, cuadrado, ocupa todo el alto del sello
    qr = QrCodeWidget(verify_url, barBorder=1)
    bounds = qr.getBounds()
    qr_size = h
    drawing = Drawing(
      qr_size, qr_size,
      transform=[qr_size / (bounds[2] - bounds[0]), 0, 0,
                 qr_size / (bounds[3] - bounds[1]), 0, 0]
    )
    drawing.add(qr)
    renderPDF.draw(drawing, c, x, y)

    # Bloque de texto a la derecha del QR; cada línea se ajusta al ancho útil
    text_x = x + qr_size + h * 0.08
    text_w = max(w - qr_size - h * 0.16, h * 0.5)

    small_size = max(h * 0.105, 4.0)
    name_size = max(h * 0.16, 5.0)

    lines: list[tuple[str, str, float]] = []

    for text in simpleSplit(TITLE, 'Helvetica', small_size, text_w)[:2]:
      lines.append((text, 'Helvetica', small_size))

    for text in simpleSplit(signer_name.upper(), 'Courier-Bold', name_size, text_w)[:3]:
      lines.append((text, 'Courier-Bold', name_size))

    for text in simpleSplit(FOOTER, 'Helvetica', small_size, text_w)[:2]:
      lines.append((text, 'Helvetica', small_size))

    # Centrado vertical del bloque completo dentro del alto del sello
    block_h = sum(size * 1.25 for _, _, size in lines)
    cursor = y + (h + block_h) / 2

    c.setFillColorRGB(0.13, 0.13, 0.13)

    for text, font, size in lines:
      cursor -= size * 1.25
      c.setFont(font, size)
      c.drawString(text_x, cursor + size * 0.25, text)

    c.save()

    return PdfReader(io.BytesIO(buffer.getvalue()))
