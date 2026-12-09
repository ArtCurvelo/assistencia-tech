// Assistente automático do app: responde por regras, com as ordens do próprio cliente.
// Sem IA e sem chave de API; nada sai do aparelho além das consultas que o app já faz.
// Quando não sabe responder, encaminha para o atendente pela conversa da ordem.

import { dateBR, money } from "./api/mappers";
import { STATUS_LABEL, type Order } from "./types";

export type AssistantAction =
  | { kind: "open"; label: string; orderId: number }
  | { kind: "request"; label: string }
  | { kind: "devices"; label: string };

export interface Reply {
  text: string;
  actions: AssistantAction[];
}

export const SUGGESTIONS = [
  "Como está meu conserto?",
  "Tem orçamento para aprovar?",
  "Quando fica pronto?",
  "Quero pedir um conserto",
  "Falar com um atendente",
] as const;

export const GREETING: Reply = {
  text: "Oi! Sou o assistente da Assistência TECH. Posso dizer como estão as suas ordens, se tem orçamento esperando, a previsão de entrega e como pedir um conserto. Se precisar, eu chamo um atendente.",
  actions: [],
};

const OPEN = new Set(["solicitado", "recebido", "em_analise", "aguardando_aprovacao", "em_reparo", "concluido"]);

/** Minúsculas e sem acentos, para comparar palavras. */
export function normalize(text: string): string {
  return text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, " ").trim();
}

const has = (t: string, words: string[]) => words.some((w) => t.includes(w));
const open = (orders: Order[]) => orders.filter((o) => OPEN.has(o.status));
const openAction = (o: Order): AssistantAction => ({ kind: "open", label: `Abrir ${o.code}`, orderId: o.id });

function statusLine(o: Order): string {
  const due = o.dueDate && o.status !== "concluido" ? `, previsão ${dateBR(o.dueDate)}` : "";
  return `• ${o.code} (${o.device || "aparelho"}): ${STATUS_LABEL[o.status]}${due}`;
}

function handOff(orders: Order[]): Reply {
  const current = open(orders)[0] ?? orders[0];
  if (!current) {
    return {
      text: "Você ainda não tem ordens. Peça um conserto e, dentro da ordem, a conversa com a equipe fica disponível.",
      actions: [{ kind: "request", label: "Solicitar serviço" }],
    };
  }
  return {
    text: `Para falar com um atendente, abra a ordem e escreva em "Fale com a assistência". A equipe responde por lá e você recebe um aviso no sino.`,
    actions: open(orders).slice(0, 3).map(openAction).concat(open(orders).length ? [] : [openAction(current)]),
  };
}

export function answer(question: string, orders: Order[]): Reply {
  const t = normalize(question);
  if (!t) return { text: "Escreva a sua dúvida ou toque numa das sugestões.", actions: [] };

  if (has(t, ["atendente", "humano", "pessoa", "falar com", "conversar com", "reclamacao", "reclamar"])) return handOff(orders);

  if (has(t, ["orcamento", "aprovar", "aprovacao", "recusar"])) {
    const waiting = orders.filter((o) => o.status === "aguardando_aprovacao");
    if (!waiting.length) return { text: "Nenhum orçamento está esperando a sua decisão agora. Quando chegar um, aviso no sino.", actions: [] };
    return {
      text: `Tem ${waiting.length === 1 ? "1 orçamento" : `${waiting.length} orçamentos`} esperando a sua decisão:\n` +
        waiting.map((o) => `• ${o.code}: ${money(o.total)}`).join("\n") + "\nAbra a ordem para aprovar ou recusar.",
      actions: waiting.slice(0, 3).map(openAction),
    };
  }

  if (has(t, ["pronto", "previsao", "prazo", "quando", "demora", "entrega"])) {
    const list = open(orders);
    if (!list.length) return { text: "Você não tem conserto em andamento agora.", actions: [{ kind: "request", label: "Solicitar serviço" }] };
    const lines = list.map((o) =>
      o.status === "concluido" ? `• ${o.code}: pronto para retirar!`
        : o.dueDate ? `• ${o.code}: previsão ${dateBR(o.dueDate)}`
          : `• ${o.code}: a previsão sai depois do diagnóstico`);
    return { text: lines.join("\n"), actions: list.slice(0, 3).map(openAction) };
  }

  if (has(t, ["pedir", "solicitar", "consertar", "conserto novo", "abrir ordem", "quebrou", "quebrado", "nao liga", "estragou", "defeito"])) {
    return {
      text: "Para pedir um conserto: escolha o aparelho (ou cadastre um), conte o que está acontecendo e diga se leva à loja ou se prefere a coleta por motoboy. A equipe recebe na hora.",
      actions: [{ kind: "request", label: "Solicitar serviço" }, { kind: "devices", label: "Meus aparelhos" }],
    };
  }

  if (has(t, ["cadastrar aparelho", "meus aparelhos", "aparelho novo", "cadastro do aparelho"])) {
    return { text: "Seus aparelhos ficam em \"Meus aparelhos\". Lá você cadastra um novo e pede o conserto dele.", actions: [{ kind: "devices", label: "Meus aparelhos" }] };
  }

  if (has(t, ["motoboy", "coleta", "buscar", "retirada em casa"])) {
    return {
      text: "Ao solicitar o serviço, escolha \"Coleta por motoboy\", informe o endereço e o período (manhã, tarde ou noite). A equipe combina a coleta com você.",
      actions: [{ kind: "request", label: "Solicitar serviço" }],
    };
  }

  if (has(t, ["pagar", "pagamento", "pix", "cartao", "dinheiro", "valor", "preco", "quanto"])) {
    const due = orders.filter((o) => o.total > o.paid && o.status !== "cancelado" && o.items.length);
    const lines = due.map((o) => `• ${o.code}: ${money(o.total - o.paid)} em aberto`);
    return {
      text: "O pagamento é feito na assistência, em dinheiro, PIX ou cartão." + (lines.length ? `\n${lines.join("\n")}` : ""),
      actions: due.slice(0, 3).map(openAction),
    };
  }

  if (has(t, ["garantia"])) {
    return { text: "As condições de garantia aparecem no comprovante da ordem entregue. Para um caso específico, fale com um atendente.", actions: handOff(orders).actions };
  }

  if (has(t, ["horario", "endereco", "onde fica", "localizacao", "telefone", "whatsapp"])) {
    return { text: "O endereço, o horário e os contatos da loja estão no site da assistência. Se preferir, chame um atendente pela conversa da sua ordem.", actions: handOff(orders).actions };
  }

  if (has(t, ["status", "como esta", "andamento", "situacao", "conserto", "ordem", "ordens", "meu aparelho"])) {
    if (!orders.length) return { text: "Você ainda não tem ordens de serviço.", actions: [{ kind: "request", label: "Solicitar serviço" }] };
    const list = open(orders);
    if (!list.length) return { text: "Nenhuma ordem em andamento. A última foi:\n" + statusLine(orders[0]), actions: [openAction(orders[0])] };
    return { text: "Suas ordens em andamento:\n" + list.map(statusLine).join("\n"), actions: list.slice(0, 3).map(openAction) };
  }

  if (/\b(oi|ola|opa|e ai)\b/.test(t) || has(t, ["bom dia", "boa tarde", "boa noite"])) return GREETING;
  if (has(t, ["obrigad", "valeu", "brigad"])) return { text: "Por nada! Se precisar, é só chamar.", actions: [] };

  return {
    text: "Não entendi bem. Posso ajudar com o andamento do conserto, orçamento, previsão, pagamento ou um pedido novo. Se preferir, chame um atendente.",
    actions: handOff(orders).actions,
  };
}
