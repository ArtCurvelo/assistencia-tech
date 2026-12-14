"""Carregamento conjunto dos dados usados pelas telas administrativas."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field

from ..data.repositories import DataGateway
from ..domain.permissions import Permission, Principal, require
from ..models import Client, Equipment, ServiceOrder, Technician


@dataclass(frozen=True)
class Catalog:
    clients: list[Client]
    equipment: list[Equipment]
    technicians: list[Technician]
    orders: list[ServiceOrder]
    clients_by_id: dict[str, Client] = field(init=False)
    equipment_by_id: dict[str, Equipment] = field(init=False)
    technicians_by_id: dict[str, Technician] = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "clients_by_id", {c.id: c for c in self.clients})
        object.__setattr__(self, "equipment_by_id", {e.id: e for e in self.equipment})
        object.__setattr__(self, "technicians_by_id", {t.id: t for t in self.technicians})


async def _no_orders() -> list:
    return []


async def load_catalog(gateway: DataGateway, principal: Principal | None, *, with_orders: bool = True) -> Catalog:
    """Cadastros para montar as telas. ``with_orders=False`` pula a lista de ordens.

    O detalhe de uma ordem só precisa dos nomes de cliente, equipamento e técnico;
    sem a lista de todas as ordens, ele gasta uma chamada a menos do limite do Xano.
    """
    require(principal, Permission.DASHBOARD_VIEW)
    # As listas não dependem umas das outras: buscadas ao mesmo tempo, a tela
    # espera uma ida ao Xano em vez de várias em sequência. O limite de requisições
    # continua respeitado pelo ``RequestPacer`` do cliente HTTP.
    clients, equipment, technicians, orders = await asyncio.gather(
        gateway.clients.list(),
        gateway.equipment.list(),
        gateway.technicians.list(),
        gateway.orders.list() if with_orders else _no_orders(),
    )
    return Catalog(clients=clients, equipment=equipment, technicians=technicians, orders=orders)
