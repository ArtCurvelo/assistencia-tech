import { FlatList, Pressable, RefreshControl, StyleSheet, Text, View } from "react-native";
import { dateBR } from "../api/mappers";
import { colors } from "../theme";
import type { Notice as NoticeT } from "../types";
import { Button, Muted, Notice } from "../ui";

export function NoticesScreen(props: {
  notices: NoticeT[];
  loading: boolean;
  error: string;
  onRefresh: () => void;
  onOpen: (notice: NoticeT) => void;
  onReadAll: () => void;
}) {
  const unread = props.notices.filter((n) => !n.read).length;
  return (
    <FlatList
      style={st.list}
      contentContainerStyle={st.content}
      data={props.notices}
      keyExtractor={(n) => String(n.id)}
      refreshControl={<RefreshControl refreshing={props.loading} onRefresh={props.onRefresh} tintColor={colors.green} />}
      ListHeaderComponent={
        <View style={st.header}>
          <Text style={st.h1}>Avisos</Text>
          <Muted>{unread === 0 ? "Nenhum aviso novo." : unread === 1 ? "1 aviso não lido." : `${unread} avisos não lidos.`}</Muted>
          <Notice text={props.error} />
          {unread > 0 && <Button label="Marcar todas como lidas" kind="outline" onPress={props.onReadAll} />}
        </View>
      }
      ListEmptyComponent={props.loading ? undefined : <Muted>Os avisos sobre as suas ordens aparecem aqui.</Muted>}
      renderItem={({ item }) => (
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={`${item.read ? "" : "Não lido: "}${item.title}`}
          onPress={() => props.onOpen(item)}
          style={[st.item, !item.read && st.unread]}
        >
          {!item.read && <View style={st.dot} />}
          <View style={st.flex}>
            <Text style={[st.title, !item.read && st.bold]}>{item.title}</Text>
            {item.text ? <Text style={st.text}>{item.text}</Text> : null}
            <Muted>{dateBR(item.at)}</Muted>
          </View>
        </Pressable>
      )}
      ItemSeparatorComponent={() => <View style={{ height: 10 }} />}
    />
  );
}

const st = StyleSheet.create({
  list: { flex: 1, backgroundColor: colors.bg },
  content: { padding: 16, paddingBottom: 48, maxWidth: 640, width: "100%", alignSelf: "center" },
  header: { gap: 12, marginBottom: 12 },
  h1: { color: colors.text, fontSize: 26, fontWeight: "800" },
  flex: { flex: 1, gap: 4 },
  item: { flexDirection: "row", gap: 12, padding: 14, borderRadius: 14, borderWidth: 1, borderColor: colors.cardBorder, backgroundColor: colors.card },
  unread: { borderColor: colors.green },
  dot: { width: 10, height: 10, borderRadius: 5, backgroundColor: colors.green, marginTop: 6 },
  title: { color: colors.text, fontSize: 16 },
  bold: { fontWeight: "700" },
  text: { color: colors.muted, fontSize: 14 },
});
