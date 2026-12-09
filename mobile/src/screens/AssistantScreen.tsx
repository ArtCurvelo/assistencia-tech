import { useRef, useState, type ComponentRef } from "react";
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { GREETING, SUGGESTIONS, answer, type AssistantAction } from "../assistant";
import { colors } from "../theme";
import type { Order } from "../types";

interface Bubble {
  id: number;
  fromBot: boolean;
  text: string;
  actions: AssistantAction[];
}

export function AssistantScreen(props: { orders: Order[]; onAction: (action: AssistantAction) => void }) {
  const [bubbles, setBubbles] = useState<Bubble[]>([{ id: 0, fromBot: true, ...GREETING }]);
  const [text, setText] = useState("");
  const scroll = useRef<ComponentRef<typeof ScrollView>>(null);

  function ask(question: string) {
    const q = question.trim();
    if (!q) return;
    const reply = answer(q, props.orders);
    setBubbles((list) => [
      ...list,
      { id: list.length, fromBot: false, text: q, actions: [] },
      { id: list.length + 1, fromBot: true, ...reply },
    ]);
    setText("");
  }

  return (
    <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : undefined} style={st.flex}>
      <ScrollView ref={scroll} style={st.flex} contentContainerStyle={st.content}
        onContentSizeChange={() => scroll.current?.scrollToEnd({ animated: true })} keyboardShouldPersistTaps="handled">
        <Text style={st.h1}>Assistente</Text>
        <Text style={st.note}>Respostas automáticas com os dados das suas ordens. Para falar com uma pessoa, peça um atendente.</Text>
        {bubbles.map((b) => (
          <View key={b.id} style={[st.bubble, b.fromBot ? st.bot : st.me]} accessibilityLabel={`${b.fromBot ? "Assistente" : "Você"}: ${b.text}`}>
            <Text style={[st.text, !b.fromBot && st.meText]}>{b.text}</Text>
            {b.actions.length > 0 && (
              <View style={st.actions}>
                {b.actions.map((a) => (
                  <Pressable key={a.label} accessibilityRole="button" accessibilityLabel={a.label}
                    onPress={() => props.onAction(a)} style={st.action}>
                    <Text style={st.actionText}>{a.label}</Text>
                  </Pressable>
                ))}
              </View>
            )}
          </View>
        ))}
      </ScrollView>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={st.suggestBar} contentContainerStyle={st.suggest}
        keyboardShouldPersistTaps="handled">
        {SUGGESTIONS.map((s) => (
          <Pressable key={s} accessibilityRole="button" accessibilityLabel={s} onPress={() => ask(s)} style={st.chip}>
            <Text style={st.chipText}>{s}</Text>
          </Pressable>
        ))}
      </ScrollView>
      <View style={st.inputRow}>
        <TextInput value={text} onChangeText={setText} placeholder="Escreva sua dúvida…" placeholderTextColor={colors.muted}
          accessibilityLabel="Sua dúvida" style={st.input} maxLength={300} onSubmitEditing={() => ask(text)} returnKeyType="send" />
        <Pressable accessibilityRole="button" accessibilityLabel="Perguntar" onPress={() => ask(text)} style={st.send}>
          <Text style={st.sendText}>Enviar</Text>
        </Pressable>
      </View>
    </KeyboardAvoidingView>
  );
}

const st = StyleSheet.create({
  flex: { flex: 1, backgroundColor: colors.bg },
  content: { padding: 16, gap: 10, maxWidth: 640, width: "100%", alignSelf: "center" },
  h1: { color: colors.text, fontSize: 26, fontWeight: "800" },
  note: { color: colors.muted, fontSize: 14, marginBottom: 6 },
  bubble: { maxWidth: "88%", padding: 12, borderRadius: 16, gap: 10 },
  bot: { alignSelf: "flex-start", backgroundColor: colors.card, borderWidth: 1, borderColor: colors.cardBorder, borderBottomLeftRadius: 4 },
  me: { alignSelf: "flex-end", backgroundColor: colors.green, borderBottomRightRadius: 4 },
  text: { color: colors.text, fontSize: 15, lineHeight: 21 },
  meText: { color: colors.bg, fontWeight: "600" },
  actions: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  action: { borderWidth: 1, borderColor: colors.green, borderRadius: 999, paddingHorizontal: 12, paddingVertical: 8, minHeight: 40, justifyContent: "center" },
  actionText: { color: colors.green, fontSize: 14, fontWeight: "700" },
  suggestBar: { flexGrow: 0, borderTopWidth: 1, borderTopColor: colors.cardBorder },
  suggest: { gap: 8, padding: 10 },
  chip: { borderWidth: 1, borderColor: colors.cardBorder, backgroundColor: colors.card, borderRadius: 999, paddingHorizontal: 12, paddingVertical: 8, minHeight: 40, justifyContent: "center" },
  chipText: { color: colors.text, fontSize: 14 },
  inputRow: { flexDirection: "row", gap: 8, padding: 10, paddingBottom: 16 },
  input: { flex: 1, minHeight: 44, borderWidth: 1, borderColor: colors.cardBorder, borderRadius: 12, paddingHorizontal: 12, color: colors.text, backgroundColor: colors.card, fontSize: 15 },
  send: { backgroundColor: colors.green, borderRadius: 12, paddingHorizontal: 16, justifyContent: "center", minHeight: 44 },
  sendText: { color: colors.bg, fontWeight: "800", fontSize: 15 },
});
