import { useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import { colors } from "../theme";
import { DEVICE_KINDS, deviceLabel, type Device, type NewDevice } from "../types";
import { Button, Card, Choice, Field, Muted, Notice } from "../ui";
import { deviceProblem } from "../validation";

const EMPTY: NewDevice = { kind: "", brand: "", model: "", serial: "", notes: "" };

export function DevicesScreen(props: {
  devices: Device[];
  loading: boolean;
  error: string;
  onAdd: (device: NewDevice) => Promise<void>;
  onRequest: (device: Device) => void;
}) {
  const [adding, setAdding] = useState(props.devices.length === 0);
  const [form, setForm] = useState<NewDevice>(EMPTY);
  const [busy, setBusy] = useState(false);
  const [warning, setWarning] = useState("");
  const [ok, setOk] = useState("");
  const set = (key: keyof NewDevice) => (value: string) => setForm((f) => ({ ...f, [key]: value }));

  async function save() {
    const problem = deviceProblem(form);
    if (problem) {
      setWarning(problem);
      return;
    }
    setBusy(true);
    setWarning("");
    try {
      await props.onAdd(form);
      setOk(`${deviceLabel(form)} cadastrado.`);
      setForm(EMPTY);
      setAdding(false);
    } catch (e) {
      setWarning(e instanceof Error ? e.message : "Não foi possível cadastrar o aparelho.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <ScrollView style={st.list} contentContainerStyle={st.content} keyboardShouldPersistTaps="handled">
      <Text style={st.h1}>Meus aparelhos</Text>
      <Notice text={props.error} />
      <Notice text={ok} kind="ok" />
      {adding ? (
        <Card title="Cadastrar aparelho">
          <Choice label="Tipo" options={DEVICE_KINDS} value={form.kind as (typeof DEVICE_KINDS)[number] | ""} onChange={set("kind")} />
          <Field label="Marca" value={form.brand} onChangeText={set("brand")} placeholder="Ex.: Samsung" />
          <Field label="Modelo" value={form.model} onChangeText={set("model")} placeholder="Ex.: Galaxy A54" />
          <Field label="Número de série (opcional)" value={form.serial} onChangeText={set("serial")} autoCapitalize="characters" />
          <Field label="Observações (opcional)" value={form.notes} onChangeText={set("notes")} multiline maxLength={500}
            placeholder="Ex.: capa azul, tela com película" />
          <Notice text={warning} />
          <Button label="Salvar aparelho" onPress={save} busy={busy} />
          {props.devices.length > 0 && <Button label="Cancelar" kind="outline" onPress={() => setAdding(false)} disabled={busy} />}
        </Card>
      ) : (
        <Button label="Cadastrar aparelho" kind="outline" onPress={() => { setOk(""); setAdding(true); }} />
      )}
      {props.devices.length === 0 && !props.loading && !adding ? <Muted>Nenhum aparelho cadastrado.</Muted> : null}
      {props.devices.map((d) => (
        <Card key={d.id}>
          <Text style={st.name}>{deviceLabel(d)}</Text>
          {d.serial ? <Muted>{`Número de série: ${d.serial}`}</Muted> : null}
          {d.notes ? <Muted>{d.notes}</Muted> : null}
          <View style={st.gap} />
          <Button label={`Solicitar serviço para ${d.model}`} onPress={() => props.onRequest(d)} />
        </Card>
      ))}
    </ScrollView>
  );
}

const st = StyleSheet.create({
  list: { flex: 1, backgroundColor: colors.bg },
  content: { padding: 16, paddingBottom: 48, gap: 12, maxWidth: 640, width: "100%", alignSelf: "center" },
  h1: { color: colors.text, fontSize: 26, fontWeight: "800" },
  name: { color: colors.text, fontSize: 17, fontWeight: "700" },
  gap: { height: 4 },
});
