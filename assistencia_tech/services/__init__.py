"""Serviços de aplicação: orquestram validação, autorização, regras de domínio e persistência."""

from .auth import AuthService, SessionResult, reset_auth_state
from .catalog import Catalog, load_catalog
from .clients import ClientDetail, ClientService
from .collab import MessageService, NotificationService, PhotoService
from .equipment import EquipmentService
from .inventory import InventoryService
from .orders import OrderService
from .portal import PortalOrder, PortalService
from .purchasing import PurchasingService
from .reports import ReportService
from .staff import StaffMember, StaffService

__all__ = [
    "AuthService",
    "Catalog",
    "ClientDetail",
    "ClientService",
    "EquipmentService",
    "InventoryService",
    "MessageService",
    "NotificationService",
    "PhotoService",
    "PurchasingService",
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
