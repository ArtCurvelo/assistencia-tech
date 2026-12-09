// Conversão das respostas do Xano (formato real dos endpoints do portal).
import assert from "node:assert/strict";
import { test } from "node:test";
import { dateBR, noticesFrom, orderCode, ordersFrom, photoFrom } from "../src/api/mappers";
import { DemoSource } from "../src/api/demo";

const jan1Utc = Date.UTC(2027, 0, 1, 1, 0); // 31/12/2026 22:00 em Brasília

test("código da ordem usa o ano no horário de Brasília", () => {
  assert.equal(orderCode(7, new Date(jan1Utc)), "OS-2026-00007");
  assert.equal(orderCode(125, new Date(Date.UTC(2026, 11, 9, 15))), "OS-2026-00125");
});

test("ordem do portal com addons vira Order com total, pago e linha do tempo", () => {
  const [o] = ordersFrom([
    {
      id: 125, created_at: Date.UTC(2026, 11, 6, 15), status: "aguardando_aprovacao", previsao_entrega: "2026-12-13",
      descricao_problema: " Tela piscando ", diagnostico: "Cabo flat", motivo_cancelamento: null,
      _itens: [{ tipo: "servico", descricao: "Troca", quantidade: 1, valor_unitario: 120 },
               { tipo: "peca", descricao: "Tela", quantidade: 2, valor_unitario: "240.5" }],
      _pagamentos: [{ valor_a_ser_pago: 100 }],
      _historico: [{ created_at: Date.UTC(2026, 11, 7), autor: "B", descricao: "segundo" },
                   { created_at: Date.UTC(2026, 11, 6), autor: "A", descricao: "primeiro" }],
      _aparelho: { aparelho: "Notebook", marca: "Dell", modelo: "Inspiron" },
      _avaliacao: null,
    },
  ]);
  assert.equal(o.code, "OS-2026-00125");
  assert.equal(o.status, "aguardando_aprovacao");
  assert.equal(o.total, 601);
  assert.equal(o.paid, 100);
  assert.equal(o.problem, "Tela piscando");
  assert.equal(o.device, "Notebook · Dell · Inspiron");
  assert.deepEqual(o.history.map((h) => h.description), ["primeiro", "segundo"]);
  assert.equal(o.rating, null);
  assert.equal(o.dueDate, "2026-12-13");
});

test("lista vem da ordem mais nova para a mais antiga e ignora lixo", () => {
  const list = ordersFrom([{ id: 1, created_at: 1000 }, "x", null, { id: 2, created_at: 2000, _avaliacao: { nota: 9, comentario: "Ótimo" } }]);
  assert.deepEqual(list.map((o) => o.id), [2, 1]);
  assert.deepEqual(list[0].rating, { score: 9, comment: "Ótimo" });
  assert.equal(list[1].status, "recebido");
});

test("avisos aceitam a página do Xano e extraem o código da ordem do link", () => {
  const [n] = noticesFrom({ items: [{ id: 3, titulo: "Nova mensagem", texto: null, lida: false,
    link: "/minha-conta/ordens/OS-2026-00118", created_at: 0 }], curPage: 1 });
  assert.equal(n.orderCode, "OS-2026-00118");
  assert.equal(n.read, false);
  assert.deepEqual(noticesFrom([{ id: 1, link: null }]).map((x) => x.orderCode), [null]);
});

test("foto traduz a etapa", () => {
  assert.equal(photoFrom({ id: 1, etapa: "diagnostico", url: "https://x/y.png" }).stage, "Diagnóstico");
});

test("data no formato brasileiro", () => {
  assert.equal(dateBR("2026-12-13"), "13/12/2026");
  assert.equal(dateBR(new Date(jan1Utc)), "31/12/2026 22:00");
});

test("demonstração aplica as mesmas regras do backend", async () => {
  const demo = new DemoSource();
  const [waiting, , delivered, cancelled] = await demo.orders();
  await assert.rejects(demo.decide(waiting.id, false, "  "), /motivo/);
  await demo.decide(waiting.id, true, "");
  await assert.rejects(demo.decide(waiting.id, true, ""), /aguardando/);
  await assert.rejects(demo.send(cancelled.id, "oi"), /cancelada/);
  await assert.rejects(demo.rate(delivered.id, 11, ""), /0 a 10/);
  await demo.rate(delivered.id, 10, "Rápido");
  await assert.rejects(demo.rate(delivered.id, 9, ""), /já foi avaliada/);
  await demo.markRead();
  assert.ok((await demo.notices()).every((n) => n.read));
});

test("cadastro usa as mesmas regras do site", async () => {
  const { isValidCpf, isValidPhone, signupProblem } = await import("../src/validation");
  assert.equal(isValidCpf("529.982.247-25"), true);
  assert.equal(isValidCpf("529.982.247-24"), false);
  assert.equal(isValidCpf("111.111.111-11"), false);
  assert.equal(isValidPhone("(11) 98765-4321"), true);
  assert.equal(isValidPhone("(11) 88765-4321"), false);
  assert.equal(isValidPhone("(01) 3456-7890"), false);
  assert.equal(isValidPhone("(21) 3456-7890"), true);
  const ok = { name: "Cliente Teste", cpf: "52998224725", email: "a@b.co", phone: "11987654321", password: "abc12345", confirm: "abc12345" };
  assert.equal(signupProblem(ok), "");
  assert.match(signupProblem({ ...ok, password: "abcdefgh", confirm: "abcdefgh" }), /letra e um número/);
  assert.match(signupProblem({ ...ok, confirm: "abc12346" }), /não conferem/);
  assert.match(signupProblem({ ...ok, email: "a@b" }), /e-mail/);
});
