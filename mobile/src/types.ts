// Tipos do app, independentes do formato do Xano (a conversão fica em api/mappers.ts).

export type Status =
  | "solicitado"
  | "recebido"
  | "em_analise"
  | "aguardando_aprovacao"
  | "em_reparo"
  | "concluido"
  | "entregue"
  | "cancelado";

export const STATUS_LABEL: Record<Status, string> = {
  solicitado: "Solicitado",
  recebido: "Recebido",
  em_analise: "Em análise",
  aguardando_aprovacao: "Aguardando aprovação",
  em_reparo: "Em reparo",
  concluido: "Concluído",
  entregue: "Entregue",
  cancelado: "Cancelado",
};

export interface OrderItem {
  kind: "servico" | "peca";
  description: string;
  quantity: number;
  unitPrice: number;
}

export interface HistoryEvent {
  at: Date;
  author: string;
  description: string;
}

export interface Rating {
  score: number;
  comment: string;
}

export interface Order {
  id: number;
  code: string;
  status: Status;
  openedAt: Date;
  dueDate: string | null; // AAAA-MM-DD
  device: string;
  problem: string;
  diagnosis: string;
  cancelReason: string;
  items: OrderItem[];
  total: number;
  paid: number;
  history: HistoryEvent[];
  rating: Rating | null;
}

export interface Photo {
  id: number;
  stage: string;
  caption: string;
  url: string;
  at: Date;
}

export interface Message {
  id: number;
  author: string;
  fromClient: boolean;
  text: string;
  at: Date;
}

export interface Notice {
  id: number;
  title: string;
  text: string;
  read: boolean;
  orderCode: string | null;
  at: Date;
}

export const DEVICE_KINDS = ["Computador", "Notebook", "Console", "Celular", "Tablet", "Outro"] as const;
export const PICKUP_PERIODS = ["Manhã", "Tarde", "Noite"] as const;

export interface NewDevice {
  kind: string;
  brand: string;
  model: string;
  serial: string;
  notes: string;
}

export interface Device extends NewDevice {
  id: number;
}

export const deviceLabel = (d: NewDevice) => [d.kind, d.brand, d.model].filter(Boolean).join(" · ");

/** Pedido de atendimento: levar à loja ou coleta por motoboy (endereço e período só na coleta). */
export interface ServiceRequest {
  deviceId: number;
  problem: string;
  delivery: "loja" | "motoboy";
  address: string;
  period: string;
}

export interface Account {
  name: string;
  email: string;
}

/** Operações do app; a mesma interface para o Xano e para a demonstração. */
export interface DataSource {
  readonly demo: boolean;
  account(): Promise<Account>;
  orders(): Promise<Order[]>;
  decide(orderId: number, approve: boolean, reason: string): Promise<void>;
  rate(orderId: number, score: number, comment: string): Promise<void>;
  photos(orderId: number): Promise<Photo[]>;
  messages(orderId: number): Promise<Message[]>;
  send(orderId: number, text: string): Promise<Message>;
  notices(): Promise<Notice[]>;
  markRead(noticeId?: number): Promise<void>;
  devices(): Promise<Device[]>;
  addDevice(device: NewDevice): Promise<Device>;
  /** Abre a ordem em "Solicitado" e devolve o id dela. */
  requestService(request: ServiceRequest): Promise<number>;
}
