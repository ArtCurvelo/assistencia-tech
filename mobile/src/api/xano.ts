// Fonte de dados real: os endpoints do portal no Xano, os mesmos que o site usa.

import type { Account, DataSource, Device, Message, NewDevice, Notice, Order, Photo, ServiceRequest } from "../types";
import { onlyDigits, type SignupForm } from "../validation";
import { deviceFrom, listOf, messageFrom, noticesFrom, ordersFrom, photoFrom } from "./mappers";

const INSTANCE = "https://x8ki-letl-twmt.n7.xano.io";
const AUTH = `${INSTANCE}/api:assistencia-tech-auth`;
const OS = `${INSTANCE}/api:assistencia-tech-os`;

/** O servidor recusou o token: a sessão precisa ser apagada. */
export class SessionExpiredError extends Error {
  constructor() {
    super("Sua sessão expirou. Entre de novo.");
  }
}

async function call(url: string, token: string | null, init: RequestInit = {}): Promise<unknown> {
  let response: Response;
  try {
    response = await fetch(url, {
      ...init,
      headers: {
        Accept: "application/json",
        ...(init.body ? { "Content-Type": "application/json" } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
  } catch {
    throw new Error("Sem conexão com o servidor. Confira a internet e tente de novo.");
  }
  const body: unknown = await response.json().catch(() => null);
  if (response.status === 401 && token) throw new SessionExpiredError();
  if (response.status === 429) throw new Error("Muitas consultas seguidas. Espere alguns segundos e tente de novo.");
  if (!response.ok) {
    const message = typeof body === "object" && body && "message" in body ? String(body.message) : "";
    throw new Error(message || "O serviço está indisponível no momento.");
  }
  return body;
}

const post = (data: unknown): RequestInit => ({ method: "POST", body: JSON.stringify(data) });

/** Entra e confere que a conta é de cliente; devolve o token só nesse caso. */
export async function login(email: string, password: string): Promise<string> {
  const result = await call(`${AUTH}/auth/login`, null, post({ email: email.trim(), password }));
  const token = typeof result === "object" && result && "authToken" in result ? String(result.authToken) : "";
  if (!token) throw new Error("Não foi possível entrar.");
  const me = (await call(`${AUTH}/auth/me`, token)) as { role?: string };
  if (me.role !== "cliente") {
    throw new Error("Este aplicativo é para clientes. A equipe usa o site da assistência.");
  }
  return token;
}

/**
 * Cria o cliente e a conta (o mesmo cadastro do site). O perfil "cliente" é fixado
 * no servidor; CPF e e-mail repetidos são recusados lá. Devolve o token da nova sessão.
 */
export async function signup(f: SignupForm): Promise<string> {
  const result = await call(`${AUTH}/auth/signup_cliente`, null, post({
    Nome: f.name.trim(),
    Cpf: onlyDigits(f.cpf),
    email: f.email.trim().toLowerCase(),
    telefone_Aparelho: onlyDigits(f.phone),
    password: f.password,
  }));
  const token = typeof result === "object" && result && "authToken" in result ? String(result.authToken) : "";
  if (!token) throw new Error("Não foi possível criar a conta.");
  return token;
}

const deviceLabelKey = (d: Device) => `${d.kind} ${d.brand} ${d.model}`.toLocaleLowerCase("pt-BR");

export class XanoSource implements DataSource {
  readonly demo = false;

  constructor(private readonly token: string) {}

  async account(): Promise<Account> {
    const me = (await call(`${AUTH}/auth/me`, this.token)) as { name?: string; email?: string };
    return { name: me.name ?? "", email: me.email ?? "" };
  }

  async orders(): Promise<Order[]> {
    return ordersFrom(await call(`${OS}/portal/minhas_ordens`, this.token));
  }

  async decide(orderId: number, approve: boolean, reason: string): Promise<void> {
    await call(`${OS}/portal/decisao_orcamento`, this.token,
      post({ os_servicos_id: orderId, aprovar: approve, motivo: approve ? null : reason.trim() }));
  }

  async rate(orderId: number, score: number, comment: string): Promise<void> {
    await call(`${OS}/portal/avaliacao`, this.token,
      post({ os_servicos_id: orderId, nota: score, comentario: comment.trim() || null }));
  }

  async photos(orderId: number): Promise<Photo[]> {
    return listOf(await call(`${OS}/portal/fotos?os_servicos_id=${orderId}`, this.token), photoFrom);
  }

  async messages(orderId: number): Promise<Message[]> {
    const list = listOf(await call(`${OS}/portal/mensagens?os_servicos_id=${orderId}`, this.token), messageFrom);
    return list.sort((a, b) => a.at.getTime() - b.at.getTime());
  }

  async send(orderId: number, text: string): Promise<Message> {
    const r = await call(`${OS}/portal/mensagens`, this.token, post({ os_servicos_id: orderId, texto: text.trim() }));
    return listOf([r], messageFrom)[0];
  }

  async notices(): Promise<Notice[]> {
    return noticesFrom(await call(`${AUTH}/notificacoes`, this.token));
  }

  async markRead(noticeId?: number): Promise<void> {
    await call(`${AUTH}/notificacoes/lidas`, this.token, post(noticeId ? { notificacao_id: noticeId } : {}));
  }

  async devices(): Promise<Device[]> {
    const list = listOf(await call(`${OS}/portal/equipamentos`, this.token), deviceFrom);
    return list.sort((a, b) => deviceLabelKey(a).localeCompare(deviceLabelKey(b), "pt-BR"));
  }

  async addDevice(d: NewDevice): Promise<Device> {
    const r = await call(`${OS}/portal/equipamentos`, this.token, post({
      aparelho: d.kind,
      marca: d.brand.trim(),
      modelo: d.model.trim(),
      numero_serie: d.serial.trim() || null,
      observacoes: d.notes.trim() || null,
    }));
    return listOf([r], deviceFrom)[0];
  }

  async requestService(r: ServiceRequest): Promise<number> {
    const courier = r.delivery === "motoboy";
    const result = await call(`${OS}/portal/solicitacao`, this.token, post({
      item_cliente_id: r.deviceId,
      descricao_problema: r.problem.trim(),
      entrega_modo: r.delivery,
      coleta_endereco: courier ? r.address.trim().replace(/\s+/g, " ") : null,
      coleta_periodo: courier ? r.period : null,
    }));
    const id = typeof result === "object" && result && "id" in result ? Number(result.id) : 0;
    if (!id) throw new Error("Não foi possível abrir a solicitação.");
    return id;
  }
}
