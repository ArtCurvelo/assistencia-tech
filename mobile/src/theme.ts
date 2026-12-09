// Cores da marca, as mesmas do site (fundo azul-marinho e verde de destaque).

import type { Status } from "./types";

export const colors = {
  bg: "#030B16",
  card: "#0B1A2C",
  cardBorder: "#1C3550",
  text: "#EEF4F0",
  muted: "#9FB3C8",
  green: "#22C46E",
  greenSoft: "#0F3A26",
  danger: "#F2777A",
  dangerSoft: "#3A1418",
  warn: "#F2C14E",
  warnSoft: "#3A2E0F",
};

export const statusColor: Record<Status, { fg: string; bg: string }> = {
  solicitado: { fg: colors.muted, bg: colors.cardBorder },
  recebido: { fg: colors.muted, bg: colors.cardBorder },
  em_analise: { fg: colors.warn, bg: colors.warnSoft },
  aguardando_aprovacao: { fg: colors.warn, bg: colors.warnSoft },
  em_reparo: { fg: colors.green, bg: colors.greenSoft },
  concluido: { fg: colors.green, bg: colors.greenSoft },
  entregue: { fg: colors.green, bg: colors.greenSoft },
  cancelado: { fg: colors.danger, bg: colors.dangerSoft },
};
