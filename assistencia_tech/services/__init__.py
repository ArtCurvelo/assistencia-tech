"""Serviços de aplicação: orquestram validação, autorização, regras de domínio e persistência."""

from .auth import AuthService, PendingSignup, SessionResult, reset_auth_state
from .catalog import Catalog, load_catalog
from .clients import ClientDetail, ClientService
from .equipment import EquipmentService
from .inventory import InventoryService
from .orders import OrderService
from .portal import PortalOrder, PortalService
from .reports import ReportService
from .staff import StaffMember, StaffService

__all__ = [
    "AuthService",
    "PendingSignup",
    "Catalog",
    "ClientDetail",
    "ClientService",
    "EquipmentService",
    "InventoryService",
    "OrderService",
    "PortalOrder",
    "PortalService",
    "ReportService",
    "SessionResult",
    "StaffMember",
    "StaffService",
    "load_catalog",
    "reset_auth_state",
]
