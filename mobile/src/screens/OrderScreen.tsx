import { useCallback, useEffect, useState } from "react";
import { Image, Pressable, RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import { dateBR, money } from "../api/mappers";
import { colors } from "../theme";
import type { DataSource, Message, Order, Photo } from "../types";
import { Button, Card, Field, Muted, Notice, Row, StatusPill } from "../ui";

type Act = (run: () => Promise<void>, done: string) => Promise<boolean>;

export function OrderScreen(props: {
  source: DataSource;
  order: Order;
  onChanged: () => Promise<Order | undefined>;
  onError: (e: unknown) => string;
}) {
  const { source, onError } = props;
  const [order, setOrder] = useState(props.order);
  const [photos, setPhotos] = useState<Photo[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [ok, setOk] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [p, m] = await Promise.all([source.photos(order.id), source.messages(order.id)]);
      setPhotos(p);
      setMessages(m);
    } catch (e) {
      setError(onError(e));
    } finally {
      setLoading(false);
    }
  }, [source, order.id, onError]);

  useEffect(() => {
    load();
  }, [load]);

  async function refresh() {
    const fresh = await props.onChanged();
    if (fresh) setOrder(fresh);
    await load();
  }

  async function act(run: () => Promise<void>, done: string): Promise<boolean> {
    setError("");
    setOk("");
    try {
      await run();
    } catch (e) {
      setError(onError(e));
      return false;
    }
    setOk(done);
    await refresh();
    return true;
  }

  return (
    <ScrollView
      style={st.page}
      contentContainerStyle={st.content}
      keyboardShouldPersistTaps="handled"
      refreshControl={<RefreshControl refreshing={loading} onRefresh={refresh} tintColor={colors.green} />}
    >
      <View style={st.head}>
        <Text style={st.h1}>{order.code}</Text>
        <StatusPill status={order.status} />
      </View>
      <Notice text={error} />
      <Notice text={ok} kind="ok" />

      <Card title="Aparelho">
        <Row label="Equipamento" value={order.device} />
        <Row label="Problema relatado" value={order.problem} />
        <Row label="Diagnóstico" value={order.diagnosis} />
        <Row label="Previsão de entrega" value={order.dueDate && order.status !== "entregue" ? dateBR(order.dueDate) : ""} />
        <Row label="Motivo do cancelamento" value={order.cancelReason} />
      </Card>

      {order.items.length > 0 && <Budget order={order} act={act} source={source} />}

      <Card title="Fotos do seu equipamento">
        {photos.length === 0 ? (
          <Muted>{loading ? "Carregando…" : "A assistência ainda não enviou fotos."}</Muted>
        ) : (
          <View style={st.photos}>
            {photos.map((p) => (
              <View key={p.id} style={st.photo}>
                {p.url ? (
                  <Image source={{ uri: p.url }} style={st.photoImg} accessibilityLabel={p.caption || `Foto da etapa ${p.stage}`} />
                ) : (
                  <View style={[st.photoImg, st.photoEmpty]}>
                    <Text style={st.photoEmptyText}>Foto de demonstração</Text>
                  </View>
                )}
                <Text style={st.photoStage}>{p.stage}</Text>
                {p.caption ? <Muted>{p.caption}</Muted> : null}
              </View>
            ))}
          </View>
        )}
      </Card>

      <Chat order={order} messages={messages} send={(text) => act(() => source.send(order.id, text).then(() => undefined), "Mensagem enviada.")} />

      {order.status === "entregue" && <RatingCard order={order} act={act} source={source} />}

      <Card title="Linha do tempo">
        {order.history.length === 0 ? <Muted>Sem eventos ainda.</Muted> : null}
        {[...order.history].reverse().map((h, i) => (
          <View key={i} style={st.event}>
            <View style={st.dot} />
            <View style={st.flex}>
              <Text style={st.eventText}>{h.description}</Text>
              <Muted>{`${dateBR(h.at)} · ${h.author}`}</Muted>
            </View>
          </View>
        ))}
      </Card>
    </ScrollView>
  );
}

function Budget({ order: o, act: run, source }: { order: Order; act: Act; source: DataSource }) {
  const [refusing, setRefusing] = useState(false);
  const [warning, setWarning] = useState("");
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const waiting = o.status === "aguardando_aprovacao";
  const go = async (approve: boolean) => {
    if (!approve && !reason.trim()) {
      setWarning("Informe o motivo da recusa.");
      return;
    }
    setWarning("");
    setBusy(true);
    await run(() => source.decide(o.id, approve, reason), approve ? "Orçamento aprovado. O reparo vai começar." : "Orçamento recusado.");
    setBusy(false);
  };
  return (
    <Card title="Orçamento">
      {o.items.map((it, i) => (
        <View key={i} style={st.item}>
          <Text style={[st.itemText, st.flex]}>{`${it.quantity}× ${it.description}`}</Text>
          <Text style={st.itemText}>{money(it.quantity * it.unitPrice)}</Text>
        </View>
      ))}
      <View style={[st.item, st.totalRow]}>
        <Text style={[st.total, st.flex]}>Total</Text>
        <Text style={st.total}>{money(o.total)}</Text>
      </View>
      {o.paid > 0 ? <Muted>{`Pago: ${money(o.paid)}`}</Muted> : null}
      {waiting && !refusing && (
        <>
          <Button label="Aprovar orçamento" onPress={() => go(true)} busy={busy} />
          <Button label="Recusar" kind="danger" onPress={() => setRefusing(true)} disabled={busy} />
        </>
      )}
      {waiting && refusing && (
        <>
          <Field label="Motivo da recusa" value={reason} onChangeText={setReason} placeholder="Ex.: ficou acima do esperado" multiline />
          <Notice text={warning} />
          <Button label="Confirmar recusa" kind="danger" onPress={() => go(false)} busy={busy} />
          <Button label="Voltar" kind="outline" onPress={() => setRefusing(false)} disabled={busy} />
        </>
      )}
    </Card>
  );
}

function Chat({ order, messages, send }: { order: Order; messages: Message[]; send: (text: string) => Promise<boolean> }) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const closed = order.status === "cancelado";
  return (
    <Card title="Fale com a assistência">
      {messages.length === 0 ? <Muted>A equipe responde por aqui.</Muted> : null}
      {messages.map((m) => (
        <View key={m.id} style={[st.bubble, m.fromClient ? st.mine : st.theirs]}>
          <Text style={st.bubbleAuthor}>{m.fromClient ? "Você" : m.author}</Text>
          <Text style={st.bubbleText}>{m.text}</Text>
          <Text style={st.bubbleAt}>{dateBR(m.at)}</Text>
        </View>
      ))}
      {closed ? (
        <Muted>Esta ordem foi cancelada; fale com a assistência pelo telefone.</Muted>
      ) : (
        <>
          <Field label="Sua mensagem" value={text} onChangeText={setText} placeholder="Escreva sua dúvida sobre esta ordem…" multiline maxLength={1000} />
          <Button
            label="Enviar"
            busy={busy}
            disabled={!text.trim()}
            onPress={async () => {
              setBusy(true);
              if (await send(text)) setText("");
              setBusy(false);
            }}
          />
        </>
      )}
    </Card>
  );
}

function RatingCard({ order, act, source }: { order: Order; act: Act; source: DataSource }) {
  const [score, setScore] = useState<number | null>(null);
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);
  if (order.rating) {
    return (
      <Card title="Sua avaliação">
        <Text style={st.score}>{`${order.rating.score}/10`}</Text>
        {order.rating.comment ? <Muted>{order.rating.comment}</Muted> : null}
      </Card>
    );
  }
  return (
    <Card title="Avalie o atendimento">
      <Muted>De 0 a 10, quanto você recomendaria a assistência?</Muted>
      <View style={st.scores}>
        {Array.from({ length: 11 }, (_, n) => (
          <Pressable
            key={n}
            accessibilityRole="radio"
            accessibilityState={{ selected: score === n }}
            accessibilityLabel={`Nota ${n}`}
            onPress={() => setScore(n)}
            style={[st.scoreBtn, score === n && st.scoreOn]}
          >
            <Text style={[st.scoreText, score === n && st.scoreTextOn]}>{n}</Text>
          </Pressable>
        ))}
      </View>
      <Field label="Comentário (opcional)" value={comment} onChangeText={setComment} multiline maxLength={500} />
      <Button
        label="Enviar avaliação"
        busy={busy}
        disabled={score === null}
        onPress={async () => {
          setBusy(true);
          await act(() => source.rate(order.id, score ?? 0, comment), "Obrigado pela avaliação!");
          setBusy(false);
        }}
      />
    </Card>
  );
}

const st = StyleSheet.create({
  page: { flex: 1, backgroundColor: colors.bg },
  content: { padding: 16, gap: 16, paddingBottom: 64, maxWidth: 640, width: "100%", alignSelf: "center" },
  flex: { flex: 1 },
  head: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap" },
  h1: { color: colors.text, fontSize: 24, fontWeight: "800" },
  item: { flexDirection: "row", gap: 12 },
  itemText: { color: colors.text, fontSize: 15 },
  totalRow: { borderTopWidth: 1, borderTopColor: colors.cardBorder, paddingTop: 10 },
  total: { color: colors.text, fontSize: 17, fontWeight: "800" },
  photos: { flexDirection: "row", flexWrap: "wrap", gap: 12 },
  photo: { width: "47%", gap: 4 },
  photoImg: { width: "100%", aspectRatio: 1, borderRadius: 12, backgroundColor: colors.bg },
  photoEmpty: { alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colors.cardBorder, borderStyle: "dashed" },
  photoEmptyText: { color: colors.muted, fontSize: 13, textAlign: "center", padding: 8 },
  photoStage: { color: colors.green, fontSize: 13, fontWeight: "700" },
  event: { flexDirection: "row", gap: 12 },
  dot: { width: 10, height: 10, borderRadius: 5, backgroundColor: colors.green, marginTop: 6 },
  eventText: { color: colors.text, fontSize: 15 },
  bubble: { borderRadius: 14, padding: 12, gap: 4, maxWidth: "88%" },
  mine: { alignSelf: "flex-end", backgroundColor: colors.greenSoft },
  theirs: { alignSelf: "flex-start", backgroundColor: colors.bg, borderWidth: 1, borderColor: colors.cardBorder },
  bubbleAuthor: { color: colors.green, fontSize: 13, fontWeight: "700" },
  bubbleText: { color: colors.text, fontSize: 15 },
  bubbleAt: { color: colors.muted, fontSize: 12 },
  scores: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  scoreBtn: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, borderColor: colors.cardBorder, alignItems: "center", justifyContent: "center" },
  scoreOn: { backgroundColor: colors.green, borderColor: colors.green },
  scoreText: { color: colors.text, fontSize: 16, fontWeight: "700" },
  scoreTextOn: { color: colors.bg },
  score: { color: colors.green, fontSize: 32, fontWeight: "800" },
});
