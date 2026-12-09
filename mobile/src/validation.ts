// Regras do cadastro, iguais às do site (assistencia_tech/domain/validators.py e passwords.py).
// O Xano confere de novo: aqui é só para avisar o cliente antes de enviar.

import { DEVICE_KINDS, PICKUP_PERIODS, type NewDevice, type ServiceRequest } from "./types";

export type SignupForm = {
  name: string;
  cpf: string;
  email: string;
  phone: string;
  password: string;
  confirm: string;
};

export const onlyDigits = (value: string) => value.replace(/\D/g, "");

function cpfCheckDigit(digits: string): number {
  const weight = digits.length + 1;
  const total = [...digits].reduce((sum, d, i) => sum + Number(d) * (weight - i), 0);
  return ((total * 10) % 11) % 10;
}

export function isValidCpf(value: string): boolean {
  const d = onlyDigits(value);
  if (d.length !== 11 || d === d[0].repeat(11)) return false;
  return cpfCheckDigit(d.slice(0, 9)) === Number(d[9]) && cpfCheckDigit(d.slice(0, 10)) === Number(d[10]);
}

export function isValidPhone(value: string): boolean {
  const d = onlyDigits(value);
  if (d.length !== 10 && d.length !== 11) return false;
  if (d.slice(0, 2).includes("0")) return false; // DDD de 11 a 99, sem zero
  return d.length === 11 ? d[2] === "9" : "2345".includes(d[2]);
}

export const isValidEmail = (value: string) => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value.trim());

export const PASSWORD_RULE = "A senha deve ter no mínimo 8 caracteres, com ao menos uma letra e um número.";

export function isValidPassword(value: string): boolean {
  return value.length >= 8 && /\p{L}/u.test(value) && /\d/.test(value);
}

/** Primeiro problema do formulário, ou "" se estiver tudo certo. */
export function signupProblem(f: SignupForm): string {
  if (f.name.trim().length < 3) return "Informe o seu nome completo.";
  if (!isValidCpf(f.cpf)) return "Informe um CPF válido.";
  if (!isValidEmail(f.email)) return "Informe um e-mail válido.";
  if (!isValidPhone(f.phone)) return "Informe um telefone válido com DDD.";
  if (!isValidPassword(f.password)) return PASSWORD_RULE;
  if (f.password !== f.confirm) return "As senhas não conferem.";
  return "";
}

// Aparelho e solicitação: as mesmas regras do site (EquipmentCreate e service_request.py).

export const MAX_ADDRESS = 200;

export function deviceProblem(d: NewDevice): string {
  if (!(DEVICE_KINDS as readonly string[]).includes(d.kind)) return "Escolha o tipo do aparelho.";
  if (!d.brand.trim() || !d.model.trim()) return "Preencha a marca e o modelo do aparelho.";
  return "";
}

export function requestProblem(r: ServiceRequest): string {
  if (!r.deviceId) return "Escolha um dos seus aparelhos.";
  if (!r.problem.trim()) return "Descreva o problema do aparelho.";
  if (r.delivery === "motoboy") {
    const address = r.address.trim().replace(/\s+/g, " ");
    if (!address) return "Informe o endereço de coleta para o motoboy.";
    if (address.length > MAX_ADDRESS) return `O endereço de coleta deve ter no máximo ${MAX_ADDRESS} caracteres.`;
    if (!(PICKUP_PERIODS as readonly string[]).includes(r.period)) return "Escolha o período da coleta: Manhã, Tarde ou Noite.";
  }
  return "";
}
