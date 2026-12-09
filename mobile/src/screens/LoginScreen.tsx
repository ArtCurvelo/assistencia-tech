import { useState } from "react";
import { Image, KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import { colors } from "../theme";
import { Button, Field, Muted, Notice } from "../ui";

export function LoginScreen(props: {
  onLogin: (email: string, password: string) => Promise<void>;
  onDemo: () => void;
  onSignup: () => void;
  message?: string;
}) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(props.message ?? "");

  async function submit() {
    if (!email.trim() || !password) {
      setError("Informe o e-mail e a senha.");
      return;
    }
    setBusy(true);
    setError("");
    try {
      await props.onLogin(email, password);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Não foi possível entrar.");
      setBusy(false);
    }
  }

  return (
    <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : undefined} style={st.flex}>
      <ScrollView contentContainerStyle={st.page} keyboardShouldPersistTaps="handled">
        <View style={st.brand}>
          <Image source={require("../../assets/icon.png")} style={st.logo} accessibilityIgnoresInvertColors />
          <Text style={st.title}>Assistência TECH</Text>
          <Muted>Acompanhe o conserto do seu aparelho.</Muted>
        </View>
        <Field label="E-mail" value={email} onChangeText={setEmail} autoCapitalize="none" autoComplete="email"
          keyboardType="email-address" placeholder="seu@email.com" />
        <Field label="Senha" value={password} onChangeText={setPassword} secureTextEntry autoComplete="password"
          placeholder="Sua senha do portal" onSubmitEditing={submit} />
        <Notice text={error} />
        <Button label="Entrar" onPress={submit} busy={busy} />
        <View style={st.or}>
          <Muted>Ainda não tem conta?</Muted>
        </View>
        <Button label="Criar conta" kind="outline" onPress={props.onSignup} disabled={busy} />
        <Button label="Ver demonstração" kind="outline" onPress={props.onDemo} disabled={busy} />
        <Muted>A demonstração usa dados fictícios e não envia nada ao servidor.</Muted>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const st = StyleSheet.create({
  flex: { flex: 1, backgroundColor: colors.bg },
  page: { padding: 24, gap: 16, paddingTop: 72, maxWidth: 480, width: "100%", alignSelf: "center" },
  brand: { alignItems: "center", gap: 8, marginBottom: 16 },
  logo: { width: 88, height: 88, borderRadius: 20 },
  title: { color: colors.text, fontSize: 28, fontWeight: "800" },
  or: { alignItems: "center", marginTop: 8 },
});
