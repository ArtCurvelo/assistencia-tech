"""Páginas públicas: início, serviços, login e cadastro."""

from __future__ import annotations

import reflex as rx

from ..components import button, feedback_message, field, logo, public_page, section_heading, stat_card
from ..state import AppState, HomeState, LoginState, RegisterState, TrackingState

HOME_SERVICES = [
    ("💻", "Computadores", "Formatação, limpeza, upgrades e diagnóstico."),
    ("🎮", "Consoles", "Manutenção preventiva e diagnóstico de falhas."),
    ("📱", "Celulares", "Análise de hardware, software e funcionamento."),
    ("💾", "Armazenamento", "Instalação de SSDs e migração de sistema."),
]

SERVICE_CATALOG = [
    ("💻", "Computadores e notebooks", "Diagnóstico e manutenção de computadores e notebooks.",
     ["Formatação", "Instalação de sistema", "Limpeza interna", "Troca de componentes", "Upgrade de memória",
      "Instalação de SSD"]),
    ("🎮", "Consoles", "Manutenção e diagnóstico de consoles.",
     ["Limpeza interna", "Manutenção preventiva", "Diagnóstico", "Temperatura", "Conectividade"]),
    ("📱", "Smartphones e tablets", "Diagnóstico e manutenção de dispositivos móveis.",
     ["Diagnóstico", "Problemas de software", "Configuração", "Recuperação do sistema"]),
]

# Etapas reais do fluxo da ordem de serviço (improve-services-and-dashboard).
SERVICE_STEPS = [
    ("1", "Recebimento", "Registramos o equipamento e o problema relatado. Você recebe o comprovante com o código "
     "da ordem, a previsão de entrega e um QR code para acompanhar."),
    ("2", "Diagnóstico", "Um técnico analisa o equipamento e registra a causa do problema antes de qualquer reparo."),
    ("3", "Orçamento", "Você recebe o orçamento detalhado, com serviços e peças, e aprova ou recusa pelo portal "
     "do cliente."),
    ("4", "Reparo", "Com o orçamento aprovado, o técnico executa o serviço. Cada etapa fica registrada no "
     "histórico da ordem."),
    ("5", "Entrega", "Equipamento pronto: você retira, quita o saldo e recebe o comprovante de entrega."),
    ("6", "Garantia", "O serviço tem 90 dias de garantia a partir da entrega. Se o defeito voltar, abrimos uma "
     "ordem em garantia, sem cobrança."),
]

SERVICE_PROMISES = [
    ("📅", "Previsão de entrega", "Toda ordem nasce com uma data prevista, informada no comprovante e na consulta."),
    ("✅", "Nada sem a sua aprovação", "O reparo só começa depois que você aprova o orçamento."),
    ("🔎", "Acompanhamento online", "Consulte o andamento pelo código da ordem, pelo QR code ou pela sua conta."),
    ("🛡️", "Garantia de 90 dias", "Prazo do Código de Defesa do Consumidor (art. 26, II) para serviços e "
     "produtos duráveis."),
]

SERVICE_FAQ = [
    ("Como acompanho o meu reparo?",
     "Pelo código da ordem (por exemplo, OS-2026-00125) na página inicial, lendo o QR code do comprovante ou "
     "entrando na sua conta, em \"Minha conta\"."),
    ("Preciso aprovar o orçamento?",
     "Sim. Depois do diagnóstico, o orçamento fica disponível no portal do cliente e o reparo só começa com a "
     "sua aprovação."),
    ("E se eu recusar o orçamento?",
     "A ordem é cancelada sem cobrança do reparo, o motivo fica registrado e o equipamento fica disponível "
     "para retirada."),
    ("Quanto tempo demora?",
     "A previsão de entrega é informada na abertura da ordem; sem um prazo combinado, consideramos 7 dias. "
     "Você acompanha qualquer mudança pela consulta."),
    ("O que a garantia cobre?",
     "O serviço realizado, por 90 dias a partir da entrega. Se o mesmo defeito voltar nesse prazo, a nova "
     "ordem é aberta em garantia e não é cobrada."),
    ("Como avalio o atendimento?",
     "Depois da entrega, o portal pede uma nota de 0 a 10 e um comentário opcional. A sua opinião ajuda a "
     "melhorar o atendimento."),
]


def _hero() -> rx.Component:
    return rx.box(
        rx.box(
            rx.text("⚡ ASSISTÊNCIA ESPECIALIZADA", class_name="eyebrow"),
            rx.heading("Seu equipamento", rx.text("funcionando de novo.", as_="span", class_name="accent"),
                       size="9", class_name="hero-title"),
            rx.text("Manutenção, diagnóstico e reparos para computadores, notebooks, consoles, celulares e outros "
                    "dispositivos.", class_name="hero-copy"),
            rx.flex(
                rx.link(button("Conhecer serviços →"), href="/servicos"),
                rx.link(button("Acompanhar meu reparo", outline=True), href="/#consulta"),
                class_name="hero-actions",
                wrap="wrap",
                gap="12px",
            ),
            class_name="hero-content",
        ),
        rx.box(
            rx.box(rx.box(class_name="status-dot"), rx.text(rx.cond(AppState.is_demo, "Demonstração acadêmica • dados fictícios",
                                                                     "Projeto acadêmico • dados do Xano")),
                   class_name="status-line"),
            rx.text("🛠️", class_name="hero-emoji"),
            rx.heading("Diagnóstico técnico", size="6"),
            rx.text("Identificamos o problema antes de realizar qualquer reparo, com transparência em cada etapa.",
                    class_name="muted"),
            rx.divider(class_name="divider"),
            rx.flex(rx.text("✓ Transparência", class_name="accent-small"),
                    rx.text("✓ Segurança", class_name="accent-small"), gap="18px"),
            class_name="hero-card",
        ),
        class_name="hero-grid page-width",
    )


def tracking_box(state=TrackingState) -> rx.Component:
    """Consulta pública; também usada pela consulta por link (``/consulta/<código>``)."""
    result = state.result
    return rx.box(
        rx.box(
            rx.text("ACOMPANHE SEU EQUIPAMENTO", class_name="eyebrow"),
            rx.heading("Saiba em que etapa está o seu reparo.", size="7"),
            rx.text("Consulte uma ordem de serviço usando o código fornecido no atendimento.", class_name="muted"),
        ),
        rx.box(
            rx.el.label("Código da Ordem de Serviço", html_for="tracking-code", class_name="form-label"),
            rx.input(id="tracking-code", value=state.tracking_code,
                     on_change=state.set_tracking_code, placeholder="Ex.: OS-2026-00125", class_name="input"),
            rx.button("Consultar", on_click=state.lookup_order, class_name="btn btn-primary"),
            rx.cond(
                state.has_result,
                rx.box(
                    rx.text(result["code"], class_name="tracking-code"),
                    rx.text(result["status"], class_name="tracking-status"),
                    rx.text(result["equipment"], class_name="muted"),
                    rx.cond(result["due_date"] != "",
                            rx.text("Previsão de entrega: ", result["due_date"], class_name="muted")),
                    rx.text("Última atualização: ", result["updated_at"], class_name="muted tiny"),
                    class_name="tracking-result",
                    role="status",
                ),
            ),
            rx.cond(
                state.tracking_message != "",
                rx.text(state.tracking_message, class_name="notice notice-" + state.tracking_kind,
                        role="status"),
            ),
            class_name="tracking-box",
        ),
        id="consulta",
        class_name="tracking page-width",
    )


def home_page() -> rx.Component:
    return public_page(
        _hero(),
        rx.grid(
            stat_card(HomeState.stats["delivered"], "Equipamentos entregues", "Ordens concluídas e entregues"),
            stat_card(HomeState.stats["in_progress"], "Em atendimento agora", "Equipamentos na assistência"),
            stat_card(HomeState.stats["nps"], "Satisfação (NPS)", rx.fragment(HomeState.stats["nps_hint"])),
            stat_card("90 dias", "Garantia", "Em todo serviço realizado"),
            columns="4",
            spacing="0",
            class_name="stats-grid page-width",
        ),
        rx.box(
            section_heading("NOSSOS SERVIÇOS", "Soluções para seus dispositivos",
                            "Do diagnóstico ao reparo, cuidamos do seu equipamento."),
            rx.grid(
                *[
                    rx.box(
                        rx.box(icon, class_name="service-icon"),
                        rx.heading(title, size="4"),
                        rx.text(desc, class_name="muted"),
                        rx.link("Saiba mais →", href="/servicos", class_name="accent-link"),
                        class_name="service-card",
                    )
                    for icon, title, desc in HOME_SERVICES
                ],
                columns="4",
                spacing="4",
            ),
            class_name="section page-width",
        ),
        tracking_box(),
        rx.box(
            rx.heading("Seu equipamento precisa de ajuda?", size="7"),
            rx.text("Conheça nossos serviços e veja como funciona o atendimento."),
            rx.link(button("Ver serviços →"), href="/servicos"),
            class_name="cta",
        ),
    )


def services_page() -> rx.Component:
    return public_page(
        rx.box(
            rx.text("SERVIÇOS", class_name="eyebrow"),
            rx.heading("O que podemos fazer pelo seu equipamento?", size="9"),
            rx.text("Serviços técnicos para diversos tipos de dispositivos.", class_name="muted"),
            class_name="page-header page-width",
        ),
        rx.vstack(
            *[
                rx.box(
                    rx.text(icon, class_name="service-large-icon"),
                    rx.box(
                        rx.heading(title, size="6"),
                        rx.text(desc, class_name="muted"),
                        rx.flex(*[rx.text("✓ " + item, class_name="service-chip") for item in items],
                                wrap="wrap", gap="10px"),
                    ),
                    class_name="service-large",
                )
                for icon, title, desc, items in SERVICE_CATALOG
            ],
            spacing="4",
            class_name="services-list page-width",
        ),
        rx.box(
            section_heading("COMO FUNCIONA", "Do recebimento à garantia",
                            "Você sabe em que etapa o seu equipamento está, do começo ao fim."),
            rx.grid(
                *[
                    rx.box(rx.text(number, class_name="step-number"), rx.heading(title, size="4"),
                           rx.text(text, class_name="muted"), class_name="step-card")
                    for number, title, text in SERVICE_STEPS
                ],
                columns=rx.breakpoints(initial="1", sm="2", lg="3"),
                spacing="4",
            ),
            class_name="section page-width",
        ),
        rx.box(
            section_heading("NOSSOS COMPROMISSOS", "Transparência em cada etapa",
                            "Regras que o próprio sistema aplica em todo atendimento."),
            rx.grid(
                *[
                    rx.box(rx.box(icon, class_name="service-icon"), rx.heading(title, size="4"),
                           rx.text(text, class_name="muted"), class_name="service-card")
                    for icon, title, text in SERVICE_PROMISES
                ],
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                spacing="4",
            ),
            class_name="section page-width",
        ),
        rx.box(
            section_heading("DÚVIDAS FREQUENTES", "Perguntas e respostas", "O que os clientes mais perguntam."),
            rx.box(
                *[
                    rx.el.details(rx.el.summary(question, class_name="faq-question"),
                                  rx.text(answer, class_name="muted faq-answer"), class_name="faq-item")
                    for question, answer in SERVICE_FAQ
                ],
                class_name="faq-list",
            ),
            class_name="section page-width",
        ),
        rx.box(
            rx.heading("Já deixou seu equipamento com a gente?", size="7"),
            rx.text("Consulte o andamento pelo código da ordem ou crie sua conta para aprovar orçamentos e "
                    "acompanhar tudo pelo portal."),
            rx.flex(
                rx.link(button("Consultar minha ordem →"), href="/#consulta"),
                rx.link(button("Criar conta", outline=True), href="/cadastro"),
                gap="12px", wrap="wrap", justify="center",
            ),
            class_name="cta",
        ),
    )


LOGIN_ICON = "logo"


def _auth_card(icon: str, title: str, subtitle: str, *children) -> rx.Component:
    return rx.center(
        rx.box(
            rx.box(logo("auth-logo", "Assistência TECH") if icon == LOGIN_ICON else rx.text(icon, class_name="auth-icon"),
                   rx.heading(title, size="7"),
                   rx.text(subtitle, class_name="muted"), class_name="auth-heading"),
            feedback_message(),
            *children,
            class_name="auth-card",
        ),
        class_name="auth-container",
    )


def _auth_input(label: str, name: str, hint: str = "", **props) -> rx.Component:
    return field(label, rx.input(name=name, required=True, class_name="input", **props), hint)


def _auth_submit(label: str) -> rx.Component:
    return rx.button(label, type="submit", loading=AppState.is_loading, disabled=AppState.is_loading,
                     class_name="btn btn-primary full-width")


def _demo_card(account) -> rx.Component:
    return rx.button(
        rx.box(rx.text(account["label"], class_name="demo-account-role"),
               rx.text(account["description"], class_name="muted tiny")),
        on_click=LoginState.quick_login(account["key"]),
        disabled=LoginState.is_loading,
        type="button",
        class_name="demo-account",
        title=account["email"],
    )


def _demo_access() -> rx.Component:
    return rx.cond(
        LoginState.is_demo,
        rx.box(
            rx.text("ACESSO RÁPIDO • CONTAS DE DEMONSTRAÇÃO", class_name="demo-label"),
            rx.grid(rx.foreach(LoginState.demo_accounts, _demo_card), columns="2", spacing="2", width="100%"),
            rx.text("Disponível somente no modo demonstração. Senhas de teste em docs/DEMO_USERS.md.",
                    class_name="muted tiny"),
            class_name="demo-access",
        ),
    )


def login_page() -> rx.Component:
    form = rx.form(
        _auth_input("E-mail", "email", type="email", placeholder="seu@email.com", custom_attrs={"autocomplete": "username"}),
        _auth_input("Senha", "password", type="password", placeholder="Digite sua senha",
                    custom_attrs={"autocomplete": "current-password"}),
        _auth_submit("Entrar"),
        on_submit=LoginState.login,
        reset_on_submit=False,
        class_name="stack-form",
    )
    return public_page(
        _auth_card(
            LOGIN_ICON, "Bem-vindo de volta", "Entre para acessar sua área.",
            rx.cond(LoginState.login_notice != "", rx.text(LoginState.login_notice, class_name="notice notice-error")),
            form,
            _demo_access(),
            rx.flex(rx.text("Ainda não possui uma conta?"),
                    rx.link("Criar conta", href="/cadastro", class_name="accent-link"), gap="8px", wrap="wrap"),
        ),
    )


def register_page() -> rx.Component:
    form = rx.form(
        _auth_input("Nome completo", "name", placeholder="Seu nome", custom_attrs={"autocomplete": "name"}),
        _auth_input("CPF", "cpf", "Com ou sem pontuação.", placeholder="000.000.000-00"),
        _auth_input("E-mail", "email", type="email", placeholder="seu@email.com", custom_attrs={"autocomplete": "email"}),
        _auth_input("Telefone", "phone", "Com DDD.", placeholder="(11) 98765-4321", custom_attrs={"autocomplete": "tel"}),
        _auth_input("Senha", "password", "Mínimo de 8 caracteres, com letras e números.", type="password",
                    custom_attrs={"autocomplete": "new-password"}),
        _auth_input("Confirme a senha", "password_confirm", type="password", custom_attrs={"autocomplete": "new-password"}),
        _auth_submit("Criar conta"),
        on_submit=RegisterState.register,
        reset_on_submit=False,
        class_name="stack-form",
    )
    return public_page(
        _auth_card(
            "+", "Criar sua conta", "Acompanhe seus equipamentos e ordens de serviço.",
            form,
            rx.flex(rx.text("Já possui uma conta?"), rx.link("Entrar", href="/login", class_name="accent-link"),
                    gap="8px", wrap="wrap"),
        ),
    )


def confirm_email_page() -> rx.Component:
    """Confirmação do e-mail por código de 6 dígitos (add-email-verification)."""
    S = RegisterState
    form = rx.form(
        rx.cond(S.pending_email == "",
                _auth_input("E-mail do cadastro", "email", type="email", custom_attrs={"autocomplete": "email"})),
        _auth_input("Código de 6 dígitos", "code", "Confira também a caixa de spam.", placeholder="000000",
                    max_length=6, custom_attrs={"autocomplete": "one-time-code", "inputmode": "numeric"}),
        _auth_submit("Confirmar e-mail"),
        on_submit=S.confirm_email,
        reset_on_submit=False,
        class_name="stack-form",
    )
    return public_page(
        _auth_card(
            "✉", "Confirme seu e-mail", "Digite o código que enviamos para o seu e-mail.",
            rx.cond(S.pending_email != "",
                    rx.text("Enviamos o código para ", rx.el.strong(S.pending_email), ".", class_name="muted")),
            rx.cond(~S.code_sent,
                    rx.text("Não conseguimos enviar o código agora. Use \"Reenviar código\" em instantes.",
                            class_name="notice notice-error")),
            rx.cond(S.demo_code != "",
                    rx.text("Modo demonstração (sem e-mail real): o código é ", rx.el.strong(S.demo_code), ".",
                            class_name="notice demo-code")),
            rx.cond(S.confirm_notice != "", rx.text(S.confirm_notice, class_name="notice", role="status")),
            form,
            rx.flex(
                rx.text("Não recebeu?"),
                rx.button("Reenviar código", type="button", on_click=S.resend_code, class_name="link-button"),
                gap="8px", wrap="wrap", align="center",
            ),
        ),
    )


def access_denied_page() -> rx.Component:
    return public_page(
        rx.center(
            rx.box(
                rx.text("🔒", class_name="auth-icon"),
                rx.heading("Acesso negado", size="7"),
                rx.text("Seu perfil não tem permissão para acessar esta página.", class_name="muted"),
                rx.cond(
                    AppState.is_authenticated,
                    rx.link(button("Ir para a minha área"), href=AppState.user_home),
                    rx.link(button("Entrar"), href="/login"),
                ),
                class_name="auth-card auth-heading",
            ),
            class_name="auth-container",
        ),
    )


def not_found_page() -> rx.Component:
    return public_page(
        rx.center(
            rx.box(
                rx.text("404", class_name="not-found-code"),
                rx.heading("Página não encontrada", size="7"),
                rx.text("O endereço acessado não existe ou foi movido.", class_name="muted"),
                rx.flex(
                    rx.cond(
                        AppState.is_authenticated,
                        rx.link(button("Ir para a minha área"), href=AppState.user_home),
                        rx.link(button("Página inicial"), href="/"),
                    ),
                    gap="12px",
                    justify="center",
                ),
                class_name="auth-card auth-heading",
            ),
            class_name="auth-container",
        ),
    )
