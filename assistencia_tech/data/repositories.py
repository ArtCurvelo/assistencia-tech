"""Interfaces internas de persistência.

Os repositórios apenas gravam e leem dados; regras de negócio ficam em
``domain`` e a orquestração em ``services``. Cada fonte de dados
(demonstração, Xano) fornece uma implementação compatível.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from ..models.collab import Notification, OrderMessage, OrderPhoto
from ..models.purchasing import PurchaseOrder, Supplier, SupplierCreate
from ..models import (
    Client,
    ClientCreate,
    Equipment,
    EquipmentCreate,
    Part,
    PartCreate,
    PublicOrderView,
    PublicStats,
    Role,
    ServiceOrder,
    StockMovement,
    Technician,
    UserAccount,
)


@runtime_checkable
class ClientRepository(Protocol):
    async def list(self) -> list[Client]: ...

    async def get(self, client_id: str) -> Client:
        """Retorna o cliente ou lança ``NotFoundError``."""
        ...

    async def create(self, data: ClientCreate) -> Client: ...

    async def update(self, client: Client) -> Client: ...

    async def delete(self, client_id: str) -> None: ...


@runtime_checkable
class EquipmentRepository(Protocol):
    async def list(self) -> list[Equipment]: ...

    async def get(self, equipment_id: str) -> Equipment:
        """Retorna o equipamento ou lança ``NotFoundError``."""
        ...

    async def create(self, data: EquipmentCreate) -> Equipment: ...

    async def update(self, equipment: Equipment) -> Equipment: ...

    async def delete(self, equipment_id: str) -> None: ...


@runtime_checkable
class TechnicianRepository(Protocol):
    async def list(self) -> list[Technician]:
        """Todos os técnicos, inclusive inativos (necessários para o histórico)."""
        ...

    async def create(self, name: str, specialty: str) -> Technician: ...

    async def update(self, technician: Technician) -> Technician: ...


@runtime_checkable
class OrderRepository(Protocol):
    async def list(self) -> list[ServiceOrder]:
        """Ordens da mais recente para a mais antiga."""
        ...

    async def get_by_code(self, code: str) -> ServiceOrder:
        """Retorna a ordem (código sem distinção de caixa) ou lança ``NotFoundError``."""
        ...

    async def next_code(self) -> str:
        """Próximo código único no formato ``OS-AAAA-NNNNN``."""
        ...

    async def create(self, order: ServiceOrder) -> ServiceOrder: ...

    async def save(self, order: ServiceOrder) -> ServiceOrder:
        """Grava o agregado completo (itens, pagamentos e histórico)."""
        ...


@runtime_checkable
class AuthProvider(Protocol):
    """Autenticação e contas de acesso (credenciais nunca saem deste provedor)."""

    async def authenticate(self, email: str, password: str) -> UserAccount:
        """Retorna a conta ou lança ``AuthenticationError`` com mensagem genérica."""
        ...

    async def get_user(self, user_id: str) -> UserAccount:
        """Retorna a conta ou lança ``NotFoundError``."""
        ...

    async def email_in_use(self, email: str) -> bool: ...

    async def register_client(self, client: Client, password: str) -> UserAccount:
        """Cria a conta com perfil Cliente associada a ``client``."""
        ...

    async def list_users(self) -> list[UserAccount]: ...

    async def create_user(
        self,
        name: str,
        email: str,
        role: Role,
        password: str,
        technician_id: str | None = None,
        specialty: str = "",
    ) -> UserAccount:
        """Cria uma conta de colaborador; o hash é calculado pelo provedor.

        ``specialty`` é usado por provedores em que o técnico é a própria conta.
        """
        ...

    async def update_user(self, user: UserAccount, new_password: str | None = None) -> UserAccount:
        """Atualiza dados da conta e, opcionalmente, define uma nova senha."""
        ...


@runtime_checkable
class PartRepository(Protocol):
    """Catálogo de peças. A quantidade só muda por movimentações (entradas e itens de ordens)."""

    async def list(self) -> list[Part]: ...

    async def get(self, part_id: str) -> Part:
        """Retorna a peça ou lança ``NotFoundError``."""
        ...

    async def create(self, data: PartCreate) -> Part: ...

    async def update(self, part: Part) -> Part:
        """Atualiza código, nome, preço, mínimo e situação; nunca a quantidade."""
        ...

    async def restock(self, part_id: str, quantity: int, author: str, note: str = "") -> Part: ...

    async def movements(self) -> list[StockMovement]:
        """Movimentações da mais recente para a mais antiga."""
        ...


@runtime_checkable
class PortalRepository(Protocol):
    """Projeções para o cliente e para a consulta pública (decisão D14)."""

    async def client_account(self, client_id: str) -> Client:
        """Cadastro do cliente da conta autenticada."""
        ...

    async def client_orders(self, client_id: str) -> list[tuple[ServiceOrder, Equipment | None]]:
        """Somente as ordens do cliente, com o equipamento de cada uma."""
        ...

    async def public_order(self, code: str) -> PublicOrderView:
        """Status público da ordem, sem dados pessoais nem valores; ou ``NotFoundError``."""
        ...

    async def client_equipment(self, client_id: str) -> list[Equipment]:
        """Equipamentos do próprio cliente (add-client-self-service)."""
        ...

    async def add_client_equipment(self, client_id: str, data: EquipmentCreate) -> Equipment:
        """Cadastra um equipamento do cliente; recusa número de série já usado."""
        ...

    async def request_service(self, client_id: str, order: ServiceOrder) -> ServiceOrder:
        """Grava a ordem solicitada pelo cliente (status Solicitado) para um equipamento dele."""
        ...

    async def delete_account(self, user_id: str, client_id: str, password: str) -> None:
        """Anonimiza o cadastro e desativa o login do titular (LGPD), mantendo as ordens."""
        ...

    async def public_stats(self) -> PublicStats:
        """Contagens agregadas para a página inicial (entregues, em atendimento, avaliações)."""
        ...

    async def save_client_decision(
        self, client_id: str, order: ServiceOrder, approve: bool, reason: str
    ) -> ServiceOrder:
        """Grava a decisão do cliente sobre o orçamento; ``order`` já vem atualizada pelo domínio."""
        ...

    async def save_rating(self, client_id: str, order: ServiceOrder) -> ServiceOrder:
        """Grava a avaliação (``order.rating``) de uma ordem do cliente; recusa se já houver uma."""
        ...


@runtime_checkable
class PhotoRepository(Protocol):
    """Fotos do equipamento nas ordens (add-order-photos)."""

    async def list(self, order_code: str) -> list[OrderPhoto]: ...

    async def add(self, order_code: str, upload, author: str, author_id: str) -> OrderPhoto:
        """``upload`` é um ``domain.photos.PhotoUpload`` já validado."""
        ...

    async def delete(self, order_code: str, photo_id: str) -> None: ...

    async def client_list(self, client_id: str, order_code: str) -> list[OrderPhoto]:
        """Só fotos visíveis de uma ordem do próprio cliente."""
        ...


@runtime_checkable
class MessageRepository(Protocol):
    """Mensagens entre cliente e equipe dentro da ordem (add-order-messages)."""

    async def list(self, order_code: str) -> list[OrderMessage]: ...

    async def add(self, order_code: str, text: str, author: str, author_id: str) -> OrderMessage: ...

    async def client_list(self, client_id: str, order_code: str) -> list[OrderMessage]: ...

    async def client_add(self, client_id: str, order_code: str, text: str, author: str,
                         author_id: str) -> OrderMessage: ...


@runtime_checkable
class NotificationRepository(Protocol):
    """Central de notificações do usuário autenticado (add-notification-center)."""

    async def mine(self, user_id: str) -> list[Notification]:
        """As mais recentes primeiro (no máximo 30)."""
        ...

    async def mark_read(self, user_id: str, notification_id: str | None = None) -> None:
        """Marca uma notificação, ou todas quando ``notification_id`` é ``None``."""
        ...


@runtime_checkable
class PurchasingRepository(Protocol):
    """Fornecedores e pedidos de compra de peças (add-suppliers-purchasing)."""

    async def suppliers(self) -> list[Supplier]: ...

    async def create_supplier(self, data: SupplierCreate) -> Supplier: ...

    async def update_supplier(self, supplier: Supplier) -> Supplier: ...

    async def purchases(self) -> list[PurchaseOrder]:
        """Pedidos do mais recente para o mais antigo."""
        ...

    async def create_purchase(self, order: PurchaseOrder) -> PurchaseOrder: ...

    async def receive_purchase(self, purchase_id: str, author: str) -> PurchaseOrder:
        """Dá entrada no estoque de todos os itens, numa só operação."""
        ...

    async def cancel_purchase(self, purchase_id: str, reason: str, author: str) -> PurchaseOrder: ...


@dataclass(frozen=True)
class DataGateway:
    """Agrupa os repositórios de uma fonte de dados."""

    source: str
    label: str
    is_demo: bool
    clients: ClientRepository
    equipment: EquipmentRepository
    technicians: TechnicianRepository
    orders: OrderRepository
    auth: AuthProvider
    portal: PortalRepository
    parts: PartRepository
    # Com contas remotas (Xano), técnicos são contas com perfil técnico e o
    # autocadastro cria cliente e conta numa só chamada (``auth.signup_client``).
    remote_accounts: bool = False
    photos: PhotoRepository | None = None
    messages: MessageRepository | None = None
    notifications: NotificationRepository | None = None
    purchasing: PurchasingRepository | None = None
