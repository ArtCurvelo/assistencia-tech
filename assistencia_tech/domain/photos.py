"""Regras das fotos do equipamento (mudança add-order-photos).

Funções puras: a aplicação e o backend Xano conferem as mesmas regras.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..data.errors import PermissionDeniedError, ValidationError
from ..models import OrderStatus, ServiceOrder
from ..models.collab import PHOTO_STAGES, OrderPhoto, PhotoStage
from ..models.users import Role
from .permissions import Principal, ensure_can_modify_order

MAX_PHOTOS = 10
MAX_BYTES = 5 * 1024 * 1024
MAX_CAPTION = 120
MIME_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
# Assinaturas dos formatos aceitos: a extensão do arquivo não basta.
_MAGIC = ((b"\xff\xd8\xff", "image/jpeg"), (b"\x89PNG\r\n\x1a\n", "image/png"))


@dataclass(frozen=True)
class PhotoUpload:
    filename: str
    content: bytes
    mime: str
    stage: PhotoStage
    caption: str
    visible_to_client: bool


def sniff_mime(content: bytes) -> str:
    """Tipo real da imagem pelos primeiros bytes ("" se não for JPEG, PNG ou WEBP)."""
    for magic, mime in _MAGIC:
        if content.startswith(magic):
            return mime
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "image/webp"
    return ""


def build_upload(filename: str, content: bytes, stage: object, caption: object, visible: object) -> PhotoUpload:
    """Valida o arquivo e os campos do formulário."""
    if not content:
        raise ValidationError("Escolha uma foto para enviar.")
    if len(content) > MAX_BYTES:
        raise ValidationError("A foto pode ter no máximo 5 MB.")
    mime = sniff_mime(content)
    if not mime:
        raise ValidationError("Envie uma imagem JPG, PNG ou WEBP.")
    stage_text = str(stage or PhotoStage.ENTRY.value).strip()
    if stage_text not in PHOTO_STAGES:
        raise ValidationError("Etapa da foto inválida.")
    text = " ".join(str(caption or "").split())
    if len(text) > MAX_CAPTION:
        raise ValidationError(f"A legenda pode ter no máximo {MAX_CAPTION} caracteres.")
    name = (filename or "foto").rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    stem = name.rsplit(".", 1)[0][:60] or "foto"
    return PhotoUpload(stem + MIME_TYPES[mime], content, mime, PhotoStage(stage_text), text,
                       str(visible).lower() not in {"false", "0", "off", "nao", "não"})


def ensure_can_add(principal: Principal, order: ServiceOrder, current: list[OrderPhoto]) -> None:
    """Equipe; o técnico só nas próprias ordens; nunca em ordem cancelada; no máximo ``MAX_PHOTOS``."""
    if not principal.is_staff:
        raise PermissionDeniedError("Somente a equipe pode anexar fotos à ordem.")
    ensure_can_modify_order(principal, order)
    if order.status == OrderStatus.CANCELLED:
        raise ValidationError("Não é possível anexar fotos a uma ordem cancelada.")
    if len(current) >= MAX_PHOTOS:
        raise ValidationError(f"Cada ordem pode ter no máximo {MAX_PHOTOS} fotos.")


def ensure_can_delete(principal: Principal, photo: OrderPhoto) -> None:
    """Quem enviou a foto ou o administrador."""
    if principal.role != Role.ADMIN and photo.author_id != principal.user_id:
        raise PermissionDeniedError("Só quem enviou a foto ou o administrador pode removê-la.")


def for_client(photos: list[OrderPhoto]) -> list[OrderPhoto]:
    """O cliente vê só as fotos marcadas como visíveis."""
    return [p for p in photos if p.visible_to_client]
