import { useState } from "react";
import { ScrollView, StyleSheet, Text } from "react-native";
import { colors } from "../theme";
import { PICKUP_PERIODS, deviceLabel, type Device, type ServiceRequest } from "../types";
import { Button, Card, Choice, Field, Muted, Notice } from "../ui";
import { MAX_ADDRESS, requestProblem } from "../validation";

type Delivery = ServiceRequest["delivery"];
const DELIVERIES: readonly Delivery[] = ["loja", "motoboy"];
const DELIVERY_NAMES = { loja: "Levo à loja", motoboy: "Coleta por motoboy" };

export function RequestScreen(props: {
  devices: Device[];
  deviceId?: number;
  onSubmit: (request: ServiceRequest) => Promise<void>;
  onAddDevice: () => void;
}) {
  const [deviceId, setDeviceId] = useState(props.deviceId ?? (props.devices.length === 1 ? props.devices[0].id : 0));
  const [problem, setProblem] = useState("");
  const [delivery, setDelivery] = useState<Delivery>("loja");
  const [address, setAddress] = useState("");
  const [period, setPeriod] = useState<(typeof PICKUP_PERIODS)[number] | "">("");
  const [busy, setBusy] = useState(false);
  const [warning, setWarning] = useState("");

  const labels = Object.fromEntries(props.devices.map((d) => [String(d.id), deviceLabel(d)]));

  async function submit() {
    const request: ServiceRequest = { deviceId, problem, delivery, address, period };
    const p = requestProblem(request);
    if (p) {
      setWarning(p);
      return;
    }
    setBusy(true);
    setWarning("");
    try {
      await props.onSubmit(request);
    } catch (e) {
      setWarning(e instanceof Error ? e.message : "Não foi possível enviar a solicitação.");
      setBusy(false);
    }
  }

  if (props.devices.length === 0) {
    return (
      <ScrollView style={st.list} contentContainerStyle={st.content}>
        <Text style={st.h1}>Solicitar serviço</Text>
        <Muted>Para pedir um conserto, cadastre primeiro o aparelho.</Muted>
        <Button label="Cadastrar aparelho" onPress={props.onAddDevice} />
      </ScrollView>
    );
  }

  return (
    <ScrollView style={st.list} contentContainerStyle={st.content} keyboardShouldPersistTaps="handled">
      <Text style={st.h1}>Solicitar serviço</Text>
      <Muted>A assistência recebe o pedido e entra em contato. O orçamento chega aqui no app para você aprovar.</Muted>
      <Card>
        <Choice label="Aparelho" options={props.devices.map((d) => String(d.id))} names={labels}
          value={deviceId ? String(deviceId) : ""} onChange={(v) => setDeviceId(Number(v))} />
        <Button label="Cadastrar outro aparelho" kind="outline" onPress={props.onAddDevice} disabled={busy} />
        <Field label="O que está acontecendo?" value={problem} onChangeText={setProblem} multiline maxLength={1000}
          placeholder="Ex.: a tela ficou preta depois de uma queda" />
        <Choice label="Como o aparelho chega até nós" options={DELIVERIES} names={DELIVERY_NAMES} value={delivery} onChange={setDelivery} />
        {delivery === "motoboy" && (
          <>
            <Field label="Endereço de coleta" value={address} onChangeText={setAddress} maxLength={MAX_ADDRESS} multiline
              autoComplete="street-address" placeholder="Rua, número, bairro e cidade" />
            <Choice label="Período da coleta" options={PICKUP_PERIODS} value={period} onChange={setPeriod} />
          </>
        )}
        <Notice text={warning} />
        <Button label="Enviar solicitação" onPress={submit} busy={busy} />
      </Card>
    </ScrollView>
  );
}

const st = StyleSheet.create({
  list: { flex: 1, backgroundColor: colors.bg },
  content: { padding: 16, paddingBottom: 48, gap: 12, maxWidth: 640, width: "100%", alignSelf: "center" },
  h1: { color: colors.text, fontSize: 26, fontWeight: "800" },
});
