import { useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import { colors } from "../theme";
import { Button, Field, Muted, Notice } from "../ui";
import { PASSWORD_RULE, signupProblem, type SignupForm } from "../validation";

const EMPTY: SignupForm = { name: "", cpf: "", email: "", phone: "", password: "", confirm: "" };

export function SignupScreen(props: { onSignup: (form: SignupForm) => Promise<void>; onBack: () => void }) {
  const [form, setForm] = useState<SignupForm>(EMPTY);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const set = (key: keyof SignupForm) => (value: string) => setForm((f) => ({ ...f, [key]: value }));

  async function submit() {
    const problem = signupProblem(form);
    if (problem) {
      setError(problem);
      return;
    }
    setBusy(true);
    setError("");
    try {
      await props.onSignup(form);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Não foi possível criar a conta.");
      setBusy(false);
    }
  }

  return (
    <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : undefined} style={st.flex}>
      <ScrollView contentContainerStyle={st.page} keyboardShouldPersistTaps="handled">
        <View style={st.head}>
          <Text style={st.title}>Criar sua conta</Text>
          <Muted>Acompanhe seus aparelhos e ordens de serviço.</Muted>
        </View>
        <Field label="Nome completo" value={form.name} onChangeText={set("name")} autoComplete="name" placeholder="Seu nome" />
        <Field label="CPF" value={form.cpf} onChangeText={set("cpf")} keyboardType="number-pad" placeholder="000.000.000-00" />
        <Field label="E-mail" value={form.email} onChangeText={set("email")} autoCapitalize="none" autoComplete="email"
          keyboardType="email-address" placeholder="seu@email.com" />
        <Field label="Telefone com DDD" value={form.phone} onChangeText={set("phone")} keyboardType="phone-pad"
          autoComplete="tel" placeholder="(11) 98765-4321" />
        <Field label="Senha" value={form.password} onChangeText={set("password")} secureTextEntry autoComplete="new-password"
          placeholder="Mínimo de 8, com letras e números" />
        <Field label="Confirme a senha" value={form.confirm} onChangeText={set("confirm")} secureTextEntry
          autoComplete="new-password" onSubmitEditing={submit} />
        <Muted>{PASSWORD_RULE}</Muted>
        <Notice text={error} />
        <Button label="Criar conta" onPress={submit} busy={busy} />
        <Button label="Já tenho conta" kind="outline" onPress={props.onBack} disabled={busy} />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const st = StyleSheet.create({
  flex: { flex: 1, backgroundColor: colors.bg },
  page: { padding: 24, gap: 14, paddingTop: 56, paddingBottom: 48, maxWidth: 480, width: "100%", alignSelf: "center" },
  head: { gap: 6, marginBottom: 8 },
  title: { color: colors.text, fontSize: 28, fontWeight: "800" },
});
