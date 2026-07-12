"""Sello visual de firma (QR + firmante incrustados en el PDF, estilo FIRMAEC)."""
import hashlib
import io
import os

from conftest import STORAGE, unique
from pypdf import PdfReader
from reportlab.pdfgen import canvas

STAMP = {'page': 0, 'x': 0.1, 'y': 0.75, 'width': 0.4}


def make_pdf(pages: int = 1) -> bytes:
  buffer = io.BytesIO()
  c = canvas.Canvas(buffer, pagesize=(612, 792))

  for n in range(pages):
    c.drawString(72, 720, f'Documento de prueba - página {n + 1}')
    c.showPage()

  c.save()

  return buffer.getvalue()


def upload_pdf(client, ctx, content: bytes):
  name = unique('doc')

  r = client.post(
    '/document/upload',
    files={'file': (f'{name}.pdf', content, 'application/pdf')},
    headers=ctx['headers'],
  )
  assert r.status_code == 201, r.text

  return name, r.json()['id']


def sign(client, ctx, name, stamp=STAMP):
  return client.post(
    f'/document/{name}/sign',
    json={
      'private_key': ctx['private_key'],
      'certificate_serial': ctx['serial'],
      'stamp': stamp,
    },
    headers=ctx['headers'],
  )


def test_stamped_sign_embeds_seal_and_stays_verifiable(client, make_cert):
  ctx = make_cert()
  original = make_pdf()
  name, doc_id = upload_pdf(client, ctx, original)

  r = sign(client, ctx, name)
  assert r.status_code == 200, r.text
  body = r.json()
  assert body['stamped'] is True

  # El PDF cambió (sello incrustado) y el hash firmado es el del PDF sellado
  stamped = open(f'{STORAGE}/docs/{name}.pdf', 'rb').read()
  assert stamped != original
  assert body['sha256'] == hashlib.sha256(stamped).hexdigest()
  assert body['sha256'] != hashlib.sha256(original).hexdigest()

  # El sello contiene los textos del formato FIRMAEC y el nombre del firmante
  text = PdfReader(io.BytesIO(stamped)).pages[0].extract_text()
  assert 'Firmado electrónicamente por' in text
  assert ctx['username'].upper() in text

  # El hash registrado se actualizó: la verificación pública sigue siendo válida
  v = client.get(f'/verify/{doc_id}').json()
  assert v['integrity_ok'] and v['signature_valid'] and v['is_valid']

  # El metadato refleja el hash del PDF sellado
  meta = client.get(f'/document/{name}.pdf?meta=1', headers=ctx['headers']).json()
  assert meta['sha256'] == body['sha256']


def test_stamp_page_out_of_range_leaves_document_intact(client, make_cert):
  ctx = make_cert()
  original = make_pdf(pages=2)
  name, _ = upload_pdf(client, ctx, original)

  r = sign(client, ctx, name, stamp={**STAMP, 'page': 5})
  assert r.status_code == 400
  assert 'fuera de rango' in r.json()['detail']

  # Nada se escribió: ni PDF modificado ni .sig huérfano
  assert open(f'{STORAGE}/docs/{name}.pdf', 'rb').read() == original
  assert not os.path.exists(f'{STORAGE}/docs/{name}.sig')


def test_stamp_on_invalid_pdf_is_rejected(client, make_cert):
  ctx = make_cert()
  fake = b'%PDF-1.4 esto no es un PDF real'
  name, _ = upload_pdf(client, ctx, fake)

  r = sign(client, ctx, name)
  assert r.status_code == 400

  assert open(f'{STORAGE}/docs/{name}.pdf', 'rb').read() == fake
  assert not os.path.exists(f'{STORAGE}/docs/{name}.sig')


def test_wrong_key_with_stamp_writes_nothing(client, make_cert):
  ctx = make_cert()
  other = make_cert()
  original = make_pdf()
  name, _ = upload_pdf(client, ctx, original)

  r = client.post(
    f'/document/{name}/sign',
    json={
      'private_key': other['private_key'],
      'certificate_serial': ctx['serial'],
      'stamp': STAMP,
    },
    headers=ctx['headers'],
  )
  assert r.status_code == 400

  # El PDF no fue sellado ni quedó firma huérfana
  assert open(f'{STORAGE}/docs/{name}.pdf', 'rb').read() == original
  assert not os.path.exists(f'{STORAGE}/docs/{name}.sig')


def test_sign_without_stamp_keeps_previous_behavior(client, make_cert):
  ctx = make_cert()
  original = make_pdf()
  name, doc_id = upload_pdf(client, ctx, original)

  r = client.post(
    f'/document/{name}/sign',
    json={'private_key': ctx['private_key'], 'certificate_serial': ctx['serial']},
    headers=ctx['headers'],
  )
  assert r.status_code == 200, r.text
  assert r.json()['stamped'] is False
  assert r.json()['sha256'] == hashlib.sha256(original).hexdigest()

  assert open(f'{STORAGE}/docs/{name}.pdf', 'rb').read() == original
  assert client.get(f'/verify/{doc_id}').json()['is_valid'] is True
