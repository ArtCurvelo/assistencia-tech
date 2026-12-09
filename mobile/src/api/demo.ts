// Modo demonstração: uma cliente e ordens fictícias em memória, com as mesmas regras
// que o backend aplica. Nada é enviado ao servidor.

import type { Account, DataSource, Device, Message, NewDevice, Notice, Order, Photo, ServiceRequest } from "../types";
import { deviceLabel } from "../types";
import { deviceProblem, requestProblem } from "../validation";
import { orderCode } from "./mappers";

const day = 24 * 60 * 60 * 1000;
const ago = (days: number, hours = 0) => new Date(Date.now() - days * day - hours * 3600 * 1000);
const inDays = (days: number) => new Date(Date.now() + days * day).toISOString().slice(0, 10);

function order(id: number, opened: Date, rest: Partial<Order>): Order {
  const items = rest.items ?? [];
  return {
    id,
    code: orderCode(id, opened),
    status: "recebido",
    openedAt: opened,
    dueDate: null,
    device: "",
    problem: "",
    diagnosis: "",
    cancelReason: "",
    items,
    total: items.reduce((s, i) => s + i.quantity * i.unitPrice, 0),
    paid: 0,
    history: [],
    rating: null,
    ...rest,
  };
}

function seed() {
  const a = ago(3);
  const b = ago(6);
  const c = ago(20);
  const d = ago(35);
  const orders: Order[] = [
    order(125, a, {
      status: "aguardando_aprovacao",
      dueDate: inDays(4),
      device: "Notebook · Dell · Inspiron 15 3520",
      problem: "Tela com listras e piscando.",
      diagnosis: "Cabo flat da tela danificado e tela com pixels mortos.",
      items: [
        { kind: "servico", description: "Troca de tela", quantity: 1, unitPrice: 120 },
        { kind: "peca", description: "Tela 15,6\" LED", quantity: 1, unitPrice: 480 },
      ],
      history: [
        { at: a, author: "Paulo (Atendente)", description: "Ordem aberta no balcão." },
        { at: ago(2), author: "Carlos (Técnico)", description: "Em análise." },
        { at: ago(1), author: "Carlos (Técnico)", description: "Orçamento enviado para aprovação." },
      ],
    }),
    order(118, b, {
      status: "em_reparo",
      dueDate: inDays(2),
      device: "Celular · Samsung · Galaxy S23",
      problem: "Bateria descarrega em poucas horas.",
      diagnosis: "Bateria com 61% de saúde.",
      items: [
        { kind: "servico", description: "Troca de bateria", quantity: 1, unitPrice: 90 },
        { kind: "peca", description: "Bateria original", quantity: 1, unitPrice: 210 },
      ],
      history: [
        { at: b, author: "Paulo (Atendente)", description: "Ordem aberta no balcão." },
        { at: ago(5), author: "Marina (Cliente)", description: "Orçamento aprovado pelo cliente." },
      ],
    }),
    order(97, c, {
      status: "entregue",
      device: "Console · Sony · PlayStation 5",
      problem: "Superaquecendo e desligando.",
      diagnosis: "Limpeza interna e troca da pasta térmica.",
      items: [{ kind: "servico", description: "Limpeza e pasta térmica", quantity: 1, unitPrice: 150 }],
      paid: 150,
      history: [
        { at: c, author: "Paulo (Atendente)", description: "Ordem aberta no balcão." },
        { at: ago(14), author: "Paulo (Atendente)", description: "Entregue ao cliente." },
      ],
    }),
    order(80, d, {
      status: "cancelado",
      device: "Tablet · Apple · iPad 9",
      problem: "Não liga.",
      cancelReason: "Cliente preferiu não fazer o reparo.",
      history: [{ at: d, author: "Paulo (Atendente)", description: "Ordem aberta no balcão." }],
    }),
  ];
  const photos: Record<number, Photo[]> = {
    125: [
      { id: 1, stage: "Entrada", caption: "Tela com listras na entrada", url: "", at: a },
      { id: 2, stage: "Diagnóstico", caption: "Cabo flat com dobra", url: "", at: ago(2) },
    ],
  };
  const messages: Record<number, Message[]> = {
    118: [
      { id: 1, author: "Carlos (Técnico)", fromClient: false, text: "A bateria chegou, a troca fica pronta em 2 dias.", at: ago(1) },
    ],
  };
  const notices: Notice[] = [
    { id: 2, title: `Orçamento da ${orders[0].code}`, text: "Sua ordem aguarda a aprovação do orçamento.", read: false, orderCode: orders[0].code, at: ago(1) },
    { id: 1, title: `Nova mensagem na ${orders[1].code}`, text: "Carlos (Técnico) escreveu.", read: false, orderCode: orders[1].code, at: ago(1, 2) },
  ];
  const devices: Device[] = [
    { id: 1, kind: "Notebook", brand: "Dell", model: "Inspiron 15 3520", serial: "", notes: "" },
    { id: 2, kind: "Celular", brand: "Samsung", model: "Galaxy S23", serial: "", notes: "" },
    { id: 3, kind: "Console", brand: "Sony", model: "PlayStation 5", serial: "", notes: "" },
    { id: 4, kind: "Tablet", brand: "Apple", model: "iPad 9", serial: "", notes: "" },
  ];
  return { orders, photos, messages, notices, devices };
}

const wait = () => new Promise((r) => setTimeout(r, 250));
const copy = <T>(v: T): T => structuredClone(v);

export class DemoSource implements DataSource {
  readonly demo = true;
  private data = seed();
  private nextId = 100;

  private find(orderId: number): Order {
    const o = this.data.orders.find((x) => x.id === orderId);
    if (!o) throw new Error("Ordem não encontrada.");
    return o;
  }

  async account(): Promise<Account> {
    return { name: "Marina Oliveira (fictícia)", email: "marina@example.test" };
  }

  async orders(): Promise<Order[]> {
    await wait();
    return copy(this.data.orders);
  }

  async decide(orderId: number, approve: boolean, reason: string): Promise<void> {
    await wait();
    const o = this.find(orderId);
    if (o.status !== "aguardando_aprovacao") throw new Error("Esta ordem não está aguardando aprovação.");
    if (!approve && !reason.trim()) throw new Error("Informe o motivo da recusa.");
    o.status = approve ? "em_reparo" : "cancelado";
    if (!approve) o.cancelReason = reason.trim();
    o.history.push({
      at: new Date(),
      author: "Marina (Cliente)",
      description: approve ? "Orçamento aprovado pelo cliente." : `Orçamento recusado: ${reason.trim()}`,
    });
  }

  async rate(orderId: number, score: number, comment: string): Promise<void> {
    await wait();
    const o = this.find(orderId);
    if (o.status !== "entregue") throw new Error("Só é possível avaliar uma ordem entregue.");
    if (o.rating) throw new Error("Esta ordem já foi avaliada.");
    if (!Number.isInteger(score) || score < 0 || score > 10) throw new Error("A nota vai de 0 a 10.");
    o.rating = { score, comment: comment.trim() };
  }

  async photos(orderId: number): Promise<Photo[]> {
    await wait();
    return copy(this.data.photos[orderId] ?? []);
  }

  async messages(orderId: number): Promise<Message[]> {
    await wait();
    return copy(this.data.messages[orderId] ?? []);
  }

  async send(orderId: number, text: string): Promise<Message> {
    await wait();
    const o = this.find(orderId);
    if (o.status === "cancelado") throw new Error("Esta ordem foi cancelada; fale com a assistência pelo telefone.");
    const value = text.trim();
    if (!value) throw new Error("Escreva a mensagem.");
    if (value.length > 1000) throw new Error("A mensagem pode ter no máximo 1000 caracteres.");
    const m: Message = { id: this.nextId++, author: "Marina (Cliente)", fromClient: true, text: value, at: new Date() };
    (this.data.messages[orderId] ??= []).push(m);
    return copy(m);
  }

  async notices(): Promise<Notice[]> {
    await wait();
    return copy(this.data.notices);
  }

  async markRead(noticeId?: number): Promise<void> {
    for (const n of this.data.notices) if (noticeId === undefined || n.id === noticeId) n.read = true;
  }

  async devices(): Promise<Device[]> {
    await wait();
    return copy(this.data.devices);
  }

  async addDevice(d: NewDevice): Promise<Device> {
    await wait();
    const problem = deviceProblem(d);
    if (problem) throw new Error(problem);
    const serial = d.serial.trim();
    if (serial && this.data.devices.some((x) => x.serial === serial)) throw new Error("Este número de série já está cadastrado.");
    const device: Device = { id: this.nextId++, kind: d.kind, brand: d.brand.trim(), model: d.model.trim(), serial, notes: d.notes.trim() };
    this.data.devices.push(device);
    return copy(device);
  }

  async requestService(r: ServiceRequest): Promise<number> {
    await wait();
    const problem = requestProblem(r);
    if (problem) throw new Error(problem);
    const device = this.data.devices.find((x) => x.id === r.deviceId);
    if (!device) throw new Error("Equipamento não encontrado.");
    const id = Math.max(...this.data.orders.map((o) => o.id)) + 1;
    const now = new Date();
    const delivery = r.delivery === "motoboy" ? `Coleta por motoboy, ${r.period.toLowerCase()}` : "Levar à loja";
    this.data.orders.unshift(order(id, now, {
      status: "solicitado",
      device: deviceLabel(device),
      problem: r.problem.trim(),
      history: [{ at: now, author: "Marina (Cliente)", description: `Atendimento solicitado pelo cliente (${delivery}). Problema relatado: ${r.problem.trim()}` }],
    }));
    return id;
  }
}
