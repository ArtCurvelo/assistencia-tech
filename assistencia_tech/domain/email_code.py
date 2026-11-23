"""Código de confirmação do e-mail (mudança add-email-verification).

Regras puras, as mesmas aplicadas pelo backend no Xano: 6 dígitos, validade de
15 minutos, até 5 tentativas erradas e reenvio no máximo a cada 60 segundos.
"""

from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta

from ..data.errors import ValidationError

CODE_LENGTH = 6
VALIDITY = timedelta(minutes=15)
MAX_ATTEMPTS = 5
RESEND_INTERVAL = timedelta(seconds=60)


def new_code() -> str:
    return "".join(secrets.choice("0123456789") for _ in range(CODE_LENGTH))


def code_hash(code: str, user_id: str) -> str:
    return hashlib.sha256(f"{code}:{user_id}".encode()).hexdigest()


@dataclass(frozen=True)
class PendingCode:
    hash: str = field(repr=False)
    expires_at: datetime
    sent_at: datetime
    attempts: int = 0


def issue(user_id: str, now: datetime) -> tuple[str, PendingCode]:
    code = new_code()
    return code, PendingCode(code_hash(code, user_id), now + VALIDITY, now)


def ensure_can_resend(pending: PendingCode | None, now: datetime) -> None:
    if pending is not None and now < pending.sent_at + RESEND_INTERVAL:
        raise ValidationError("Aguarde um minuto para pedir outro código.")


def check(pending: PendingCode | None, user_id: str, code: str, now: datetime) -> PendingCode | None:
    """Confere o código. Retorna ``None`` quando está certo; senão lança, com as tentativas atualizadas."""
    if pending is None:
        raise ValidationError("Não há confirmação pendente para este e-mail.")
    if pending.attempts >= MAX_ATTEMPTS:
        raise ValidationError("Muitas tentativas. Peça um novo código.")
    if now > pending.expires_at:
        raise ValidationError("O código expirou. Peça um novo código.")
    if code_hash((code or "").strip(), user_id) != pending.hash:
        raise WrongCode(replace(pending, attempts=pending.attempts + 1))
    return None


class WrongCode(ValidationError):
    def __init__(self, pending: PendingCode) -> None:
        super().__init__("Código incorreto.")
        self.pending = pending
