// Peças visuais compartilhadas pelas telas.

import type { ReactNode } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import type { TextInputProps } from "react-native";
import { colors, statusColor } from "./theme";
import type { Status } from "./types";
import { STATUS_LABEL } from "./types";

export function Card({ children, title }: { children: ReactNode; title?: string }) {
  return (
    <View style={s.card}>
      {title ? <Text style={s.cardTitle}>{title}</Text> : null}
      {children}
    </View>
  );
}

export function StatusPill({ status }: { status: Status }) {
  const c = statusColor[status];
  return (
    <View style={[s.pill, { backgroundColor: c.bg }]}>
      <Text style={[s.pillText, { color: c.fg }]}>{STATUS_LABEL[status]}</Text>
    </View>
  );
}

type ButtonKind = "primary" | "outline" | "danger";

export function Button(props: { label: string; onPress: () => void; kind?: ButtonKind; busy?: boolean; disabled?: boolean }) {
  const kind = props.kind ?? "primary";
  const off = props.disabled || props.busy;
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={props.label}
      accessibilityState={{ disabled: !!off, busy: !!props.busy }}
      onPress={off ? undefined : props.onPress}
      style={({ pressed }) => [s.button, s[kind], off && s.off, pressed && !off && s.pressed]}
    >
      {props.busy ? (
        <ActivityIndicator color={kind === "primary" ? colors.bg : colors.text} />
      ) : (
        <Text style={[s.buttonText, kind === "primary" ? s.onPrimary : kind === "danger" ? s.onDanger : s.onOutline]}>
          {props.label}
        </Text>
      )}
    </Pressable>
  );
}

export function Field(props: TextInputProps & { label: string }) {
  const { label, style, ...rest } = props;
  return (
    <View style={s.field}>
      <Text style={s.label}>{label}</Text>
      <TextInput placeholderTextColor={colors.muted} style={[s.input, style]} accessibilityLabel={label} {...rest} />
    </View>
  );
}

export function Notice({ text, kind = "error" }: { text: string; kind?: "error" | "ok" }) {
  if (!text) return null;
  return (
    <View accessibilityRole="alert" style={[s.notice, kind === "ok" ? s.noticeOk : s.noticeError]}>
      <Text style={[s.noticeText, { color: kind === "ok" ? colors.green : colors.danger }]}>{text}</Text>
    </View>
  );
}

export function Row({ label, value }: { label: string; value: string }) {
  if (!value) return null;
  return (
    <View style={s.row}>
      <Text style={s.rowLabel}>{label}</Text>
      <Text style={s.rowValue}>{value}</Text>
    </View>
  );
}

export function Muted({ children }: { children: ReactNode }) {
  return <Text style={s.muted}>{children}</Text>;
}

export const s = StyleSheet.create({
  card: { backgroundColor: colors.card, borderColor: colors.cardBorder, borderWidth: 1, borderRadius: 16, padding: 16, gap: 12 },
  cardTitle: { color: colors.text, fontSize: 18, fontWeight: "700" },
  pill: { alignSelf: "flex-start", borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4 },
  pillText: { fontSize: 13, fontWeight: "700" },
  button: { borderRadius: 12, paddingVertical: 14, paddingHorizontal: 16, alignItems: "center", justifyContent: "center", minHeight: 50 },
  primary: { backgroundColor: colors.green },
  outline: { borderWidth: 1, borderColor: colors.cardBorder, backgroundColor: "transparent" },
  danger: { borderWidth: 1, borderColor: colors.danger, backgroundColor: "transparent" },
  off: { opacity: 0.5 },
  pressed: { opacity: 0.8 },
  buttonText: { fontSize: 16, fontWeight: "700" },
  onPrimary: { color: colors.bg },
  onOutline: { color: colors.text },
  onDanger: { color: colors.danger },
  field: { gap: 6 },
  label: { color: colors.muted, fontSize: 14, fontWeight: "600" },
  input: { backgroundColor: colors.bg, color: colors.text, borderColor: colors.cardBorder, borderWidth: 1, borderRadius: 12, paddingHorizontal: 14, paddingVertical: 12, fontSize: 16 },
  notice: { borderRadius: 12, padding: 12, borderWidth: 1 },
  noticeError: { backgroundColor: colors.dangerSoft, borderColor: colors.danger },
  noticeOk: { backgroundColor: colors.greenSoft, borderColor: colors.green },
  noticeText: { fontSize: 15 },
  row: { gap: 2 },
  rowLabel: { color: colors.muted, fontSize: 13 },
  rowValue: { color: colors.text, fontSize: 16 },
  muted: { color: colors.muted, fontSize: 14 },
});

/** Escolha única entre poucas opções (tipo do aparelho, forma de entrega, período). */
export function Choice<T extends string>(props: { label: string; options: readonly T[]; value: T | ""; onChange: (v: T) => void; names?: Partial<Record<T, string>> }) {
  return (
    <View style={c.wrap}>
      <Text style={c.label}>{props.label}</Text>
      <View accessibilityRole="radiogroup" accessibilityLabel={props.label} style={c.row}>
        {props.options.map((o) => {
          const on = props.value === o;
          return (
            <Pressable key={o} accessibilityRole="radio" accessibilityState={{ selected: on }} accessibilityLabel={props.names?.[o] ?? o}
              onPress={() => props.onChange(o)} style={[c.chip, on && c.on]}>
              <Text style={[c.text, on && c.textOn]}>{props.names?.[o] ?? o}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

const c = StyleSheet.create({
  wrap: { gap: 6 },
  label: { color: colors.muted, fontSize: 14, fontWeight: "600" },
  row: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  chip: { paddingHorizontal: 14, paddingVertical: 10, borderRadius: 999, borderWidth: 1, borderColor: colors.cardBorder, backgroundColor: colors.card, minHeight: 44, justifyContent: "center" },
  on: { borderColor: colors.green, backgroundColor: colors.green },
  text: { color: colors.text, fontSize: 15, fontWeight: "600" },
  textOn: { color: colors.bg },
});
