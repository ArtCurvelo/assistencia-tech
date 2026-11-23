"""Confirmação do e-mail por código (mudança add-email-verification)."""

import pathlib
from datetime import datetime, timedelta

import pytest

from assistencia_tech.data.demo import build_demo_gateway
from assistencia_tech.data.errors import EmailNotVerifiedError, ValidationError
from assistencia_tech.domain import email_code
from assistencia_tech.domain.clock import BRT
from assistencia_tech.services import AuthService, reset_auth_state
from tests.test_xano_repositories import CLIENT_USER, FakeXano, gateway_for

pytestmark = pytest.mark.anyio

NOW = datetime(2026, 11, 23, 10, 0, tzinfo=BRT)
FORM = {"name": "Bruna Lacerda", "cpf": "529.982.247-25", "email": "Bruna@Gmail.com", "phone": "(11) 98765-4321",
        "password": "Bruna2026x", "password_confirm": "Bruna2026x"}
ROOT = pathlib.Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def _clean_auth():
    reset_auth_state()
    yield
    reset_auth_state()


# ----------------------------------------------------------------------
# Regras do código
# ----------------------------------------------------------------------
def test_code_has_six_digits_and_only_the_hash_is_kept():
    code, pending = email_code.issue("42", NOW)
    assert len(code) == 6 and code.isdigit()
    assert code not in repr(pending) and pending.hash == email_code.code_hash(code, "42")
    assert pending.expires_at == NOW + timedelta(minutes=15)


def test_wrong_expired_and_exhausted_codes():
    code, pending = email_code.issue("42", NOW)
    wrong = "000000" if code != "000000" else "111111"
    with pytest.raises(email_code.WrongCode) as info:
        email_code.check(pending, "42", wrong, NOW)
    assert info.value.pending.attempts == 1 and info.value.user_message == "Código incorreto."
    with pytest.raises(ValidationError, match="expirou"):
        email_code.check(pending, "42", code, NOW + timedelta(minutes=20))
    exhausted = info.value.pending.__class__(pending.hash, pending.expires_at, pending.sent_at, attempts=5)
    with pytest.raises(ValidationError, match="Muitas tentativas"):
        email_code.check(exhausted, "42", code, NOW)  # nem o código certo passa
    assert email_code.check(pending, "42", code, NOW) is None
    with pytest.raises(ValidationError, match="Aguarde um minuto"):
        email_code.ensure_can_resend(pending, NOW + timedelta(seconds=30))
    email_code.ensure_can_resend(pending, NOW + timedelta(seconds=61))


# ----------------------------------------------------------------------
# Fluxo na demonstração
# ----------------------------------------------------------------------
async def test_signup_needs_the_code_before_entering():
    gw = build_demo_gateway(lambda: 2026)
    auth = AuthService(gw)
    pending = await auth.register_client(FORM)
    assert pending.email == "bruna@gmail.com" and len(pending.demo_code) == 6
    with pytest.raises(EmailNotVerifiedError):
        await auth.login("bruna@gmail.com", "Bruna2026x")
    with pytest.raises(ValidationError, match="6 dígitos"):
        await auth.confirm_email("bruna@gmail.com", "12")
    token, principal = await auth.confirm_email("bruna@gmail.com", pending.demo_code)
    assert principal.client_id and (await auth.resolve(token)).principal == principal
    _, again = await auth.login("bruna@gmail.com", "Bruna2026x")
    assert again.user_id == principal.user_id
    with pytest.raises(ValidationError, match="Não há confirmação pendente"):
        await auth.confirm_email("bruna@gmail.com", pending.demo_code)


async def test_resend_replaces_the_code_and_is_silent_for_unknown_emails():
    gw = build_demo_gateway(lambda: 2026)
    auth = AuthService(gw)
    first = await auth.register_client(FORM)
    with pytest.raises(ValidationError, match="Aguarde um minuto"):
        await auth.resend_code("bruna@gmail.com")
    await auth.resend_code("ninguem@gmail.com")  # mesma resposta: não revela quem tem conta
    assert auth.demo_code("ninguem@gmail.com") == "" and auth.demo_code("bruna@gmail.com") == first.demo_code


async def test_existing_and_staff_accounts_stay_confirmed():
    auth = AuthService(build_demo_gateway(lambda: 2026))
    _, principal = await auth.login("marina@example.test", "cliente2026")
    assert principal.client_id == "1"


# ----------------------------------------------------------------------
# Xano
# ----------------------------------------------------------------------
async def test_xano_login_of_unconfirmed_account_asks_for_confirmation():
    body = {"code": "ERROR_CODE_INPUT_ERROR", "message": "Confirme seu e-mail com o código enviado antes de entrar.",
            "payload": ""}
    fake = FakeXano({("POST", "/auth/login"): (400, body)})
    with pytest.raises(EmailNotVerifiedError):
        await AuthService(gateway_for(fake)).login("bruna@gmail.com", "Bruna2026x")


async def test_xano_wrong_code_message_comes_from_the_backend_and_resend_is_public():
    body = {"code": "ERROR_CODE_INPUT_ERROR", "message": "Código incorreto.", "payload": ""}
    fake = FakeXano({("POST", "/auth/confirmar_email"): (400, body),
                     ("POST", "/auth/reenviar_codigo"): (200, {"solicitado": True}),
                     ("GET", "/auth/me"): (200, CLIENT_USER)})
    auth = AuthService(gateway_for(fake))
    with pytest.raises(ValidationError, match="Código incorreto"):
        await auth.confirm_email("bruna@gmail.com", "123456")
    await auth.resend_code("Bruna@Gmail.com")
    resend = next(c for c in fake.calls if c[2] == "/auth/reenviar_codigo")
    assert resend[3] == {"email": "bruna@gmail.com"} and resend[4] is None  # sem token
    assert auth.demo_code("bruna@gmail.com") == ""  # o código nunca vem da API


def test_xano_code_never_leaves_user_records():
    for path in ("xano/api/atech_auth/usuarios_post.xs", "xano/api/atech_auth/usuarios/user_id_patch.xs",
                 "xano/function/atech_usuario_autorizado.xs"):
        assert '|unset:"codigo_hash"' in (ROOT / path).read_text(encoding="utf-8"), path
    for path in ("xano/api/atech_auth/usuarios_get.xs", "xano/api/atech_auth/auth/me_get.xs"):
        assert "codigo_hash" not in (ROOT / path).read_text(encoding="utf-8"), path
    signup = (ROOT / "xano/api/atech_auth/auth/signup_cliente_post.xs").read_text(encoding="utf-8")
    assert "authToken" not in signup and "email_verificado: false" in signup
    sender = (ROOT / "xano/function/atech_enviar_email.xs").read_text(encoding="utf-8")
    assert "$env.SENDGRID_API_KEY" in sender and "SG." not in sender  # chave só no ambiente
