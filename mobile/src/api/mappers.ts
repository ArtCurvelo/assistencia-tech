// Conversão das respostas do Xano (nomes em português, datas em ms) para os tipos do app.
// Mesmas regras de assistencia_tech/data/xano/mappers.py.

import type { Device, HistoryEvent, Message, Notice, Order, OrderItem, Photo, Rating, Status } from "../types";
import { STATUS_LABEL } from "../types";

type Rec = Record<string, unknown>;

const BRT_OFFSET_MS = -3 * 60 * 60 * 1000;
const STAGES: Record<string, string> = {
  entrada: "Entrada",
  diagnostico: "Diagnóstico",
  reparo: "Reparo",
  entrega: "Entrega",
};

const isRec = (v: unknown): v is Rec => typeof v === "object" && v !== null && !Array.isArray(v);
const records = (v: unknown): Rec[] => (Array.isArray(v) ? v.filter(isRec) : []);
const text = (v: unknown): string => (typeof v === "string" ? v.trim() : "");
const num = (v: unknown): number => {
  const n = typeof v === "number" ? v : typeof v === "string" ? Number(v) : NaN;
  return Number.isFinite(n) ? n : 0;
};

export function toDate(v: unknown): Date {
  if (typeof v === "number") return new Date(v);
  if (typeof v === "string" && v) {
    const d = new Date(v);
    if (!Number.isNaN(d.getTime())) return d;
  }
  return new Date(0);
}

/** OS-AAAA-NNNNN: ano de abertura no horário de Brasília e o id com 5 dígitos. */
export function orderCode(id: number, openedAt: Date): string {
  const year = new Date(openedAt.getTime() + BRT_OFFSET_MS).getUTCFullYear();
  return `OS-${year}-${String(id).padStart(5, "0")}`;
}

function status(v: unknown): Status {
  const s = text(v);
  return (s in STATUS_LABEL ? s : "recebido") as Status;
}

function item(r: Rec): OrderItem {
  return {
    kind: text(r.tipo) === "peca" ? "peca" : "servico",
    description: text(r.descricao),
    quantity: Math.max(1, num(r.quantidade) || 1),
    unitPrice: num(r.valor_unitario),
  };
}

function rating(v: unknown): Rating | null {
  if (!isRec(v) || v.nota === null || v.nota === undefined) return null;
  return { score: num(v.nota), comment: text(v.comentario) };
}

export function deviceFrom(r: Rec): Device {
  return {
    id: num(r.id),
    kind: text(r.aparelho),
    brand: text(r.marca),
    model: text(r.modelo),
    serial: text(r.numero_serie),
    notes: text(r.observacoes),
  };
}

function device(v: unknown): string {
  if (!isRec(v)) return "";
  return [text(v.aparelho), text(v.marca), text(v.modelo)].filter(Boolean).join(" · ");
}

export function orderFrom(r: Rec): Order {
  const openedAt = toDate(r.created_at);
  const items = records(r._itens).map(item);
  const history: HistoryEvent[] = records(r._historico)
    .map((h) => ({ at: toDate(h.created_at), author: text(h.autor), description: text(h.descricao) }))
    .sort((a, b) => a.at.getTime() - b.at.getTime());
  const due = text(r.previsao_entrega);
  return {
    id: num(r.id),
    code: orderCode(num(r.id), openedAt),
    status: status(r.status),
    openedAt,
    dueDate: due ? due.slice(0, 10) : null,
    device: device(r._aparelho),
    problem: text(r.descricao_problema),
    diagnosis: text(r.diagnostico),
    cancelReason: text(r.motivo_cancelamento),
    items,
    total: items.reduce((sum, i) => sum + i.quantity * i.unitPrice, 0),
    paid: records(r._pagamentos).reduce((sum, p) => sum + num(p.valor_a_ser_pago), 0),
    history,
    rating: rating(r._avaliacao),
  };
}

export function ordersFrom(v: unknown): Order[] {
  return records(v)
    .map(orderFrom)
    .sort((a, b) => b.openedAt.getTime() - a.openedAt.getTime());
}

export function photoFrom(r: Rec): Photo {
  return {
    id: num(r.id),
    stage: STAGES[text(r.etapa)] ?? "Entrada",
    caption: text(r.legenda),
    url: text(r.url),
    at: toDate(r.created_at),
  };
}

export function messageFrom(r: Rec): Message {
  return {
    id: num(r.id),
    author: text(r.autor_nome),
    fromClient: r.do_cliente === true,
    text: text(r.texto),
    at: toDate(r.created_at),
  };
}

/** O link do aviso aponta para uma tela do site; o app só precisa do código da ordem. */
export function noticeFrom(r: Rec): Notice {
  const match = /OS-\d{4}-\d{5}/.exec(text(r.link));
  return {
    id: num(r.id),
    title: text(r.titulo),
    text: text(r.texto),
    read: r.lida === true,
    orderCode: match ? match[0] : null,
    at: toDate(r.created_at),
  };
}

/** GET /notificacoes devolve uma página ({items: [...]}) ; aceita também a lista pura. */
export function noticesFrom(v: unknown): Notice[] {
  const list = isRec(v) ? v.items : v;
  return records(list).map(noticeFrom);
}

export const listOf = <T>(v: unknown, f: (r: Rec) => T): T[] => records(v).map(f);

export function money(v: number): string {
  return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export function dateBR(d: Date | string): string {
  if (typeof d === "string") {
    const [y, m, day] = d.split("-");
    return `${day}/${m}/${y}`;
  }
  const local = new Date(d.getTime() + BRT_OFFSET_MS);
  const dd = String(local.getUTCDate()).padStart(2, "0");
  const mm = String(local.getUTCMonth() + 1).padStart(2, "0");
  const hh = String(local.getUTCHours()).padStart(2, "0");
  const mi = String(local.getUTCMinutes()).padStart(2, "0");
  return `${dd}/${mm}/${local.getUTCFullYear()} ${hh}:${mi}`;
}
