"""Fotos do equipamento no Xano (mudança add-order-photos).

O arquivo fica no armazenamento privado do Xano; a listagem traz links
assinados que expiram em 1 hora.
"""

from __future__ import annotations

from typing import Any

from ...domain.photos import PhotoUpload
from ...models.collab import OrderPhoto, PhotoStage
from ..errors import UnexpectedError
from . import mappers
from .base import XanoRepository, numeric_id

STAGE_FROM_XANO = {"entrada": PhotoStage.ENTRY, "diagnostico": PhotoStage.DIAGNOSIS, "reparo": PhotoStage.REPAIR,
                   "entrega": PhotoStage.DELIVERY}
STAGE_TO_XANO = {v: k for k, v in STAGE_FROM_XANO.items()}


def photo_from(record: dict[str, Any], order_code: str) -> OrderPhoto:
    stage = STAGE_FROM_XANO.get(mappers._text(record.get("etapa")) or "entrada")
    url = mappers._text(record.get("url"))
    if stage is None or not url:
        raise UnexpectedError(detail=f"foto inválida: etapa={record.get('etapa')!r}")
    return OrderPhoto(
        id=mappers._id(record.get("id")),
        order_code=order_code,
        stage=stage,
        caption=mappers._text(record.get("legenda")),
        url=url,
        author=mappers._text(record.get("autor")) or "Equipe",
        author_id=mappers._id(record.get("autor_id")) if record.get("autor_id") else "",
        visible_to_client=record.get("visivel_cliente") is not False,
        at=mappers._required_datetime(record.get("created_at")),
    )


def _order_id(code: str) -> int:
    return numeric_id(str(mappers.parse_order_code(code)[1]), "Ordem de serviço")


class XanoPhotoRepository(XanoRepository):
    async def list(self, order_code: str) -> list[OrderPhoto]:
        rows = await self._list("photos.list", params={"os_servicos_id": _order_id(order_code)})
        return [photo_from(r, order_code) for r in rows]

    async def add(self, order_code: str, upload: PhotoUpload, author: str, author_id: str) -> OrderPhoto:
        fields = {
            "os_servicos_id": str(_order_id(order_code)),
            "etapa": STAGE_TO_XANO[upload.stage],
            "legenda": upload.caption,
            "visivel_cliente": "true" if upload.visible_to_client else "false",
        }
        files = {"arquivo": (upload.filename, upload.content, upload.mime)}
        return photo_from(await self._record("photos.add", data=fields, files=files), order_code)

    async def delete(self, order_code: str, photo_id: str) -> None:
        await self._call("photos.delete", path_params={"os_foto_id": numeric_id(photo_id, "Foto")})

    async def client_list(self, client_id: str, order_code: str) -> list[OrderPhoto]:
        rows = await self._list("photos.client_list", params={"os_servicos_id": _order_id(order_code)})
        return [photo_from(r, order_code) for r in rows]
