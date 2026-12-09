import { FlatList, Pressable, RefreshControl, StyleSheet, Text, View } from "react-native";
import { dateBR } from "../api/mappers";
import { colors } from "../theme";
import type { Order } from "../types";
import { Button, Card, Muted, Notice, StatusPill } from "../ui";

export function OrdersScreen(props: {
  orders: Order[];
  loading: boolean;
  error: string;
  onRefresh: () => void;
  onOpen: (order: Order) => void;
  onRequest: () => void;
  onDevices: () => void;
  onAssistant: () => void;
}) {
  return (
    <FlatList
      style={st.list}
      contentContainerStyle={st.content}
      data={props.orders}
      keyExtractor={(o) => String(o.id)}
      refreshControl={<RefreshControl refreshing={props.loading} onRefresh={props.onRefresh} tintColor={colors.green} />}
      ListHeaderComponent={
        <View style={st.header}>
          <Text style={st.h1}>Minhas ordens</Text>
          <View style={st.actions}>
            <View style={st.flex}><Button label="Solicitar serviço" onPress={props.onRequest} /></View>
            <View style={st.flex}><Button label="Meus aparelhos" kind="outline" onPress={props.onDevices} /></View>
          </View>
          <Button label="💬 Tirar dúvidas com o assistente" kind="outline" onPress={props.onAssistant} />
          <Notice text={props.error} />
        </View>
      }
      ListEmptyComponent={props.loading ? undefined : <Muted>Você ainda não tem ordens de serviço.</Muted>}
      renderItem={({ item }) => (
        <Pressable accessibilityRole="button" accessibilityLabel={`Abrir ${item.code}`} onPress={() => props.onOpen(item)}>
          <Card>
            <View style={st.top}>
              <Text style={st.code}>{item.code}</Text>
              <StatusPill status={item.status} />
            </View>
            <Text style={st.device}>{item.device || "Aparelho"}</Text>
            <Muted>
              {item.status === "aguardando_aprovacao"
                ? "Orçamento esperando a sua decisão"
                : item.dueDate && !["entregue", "cancelado"].includes(item.status)
                  ? `Previsão: ${dateBR(item.dueDate)}`
                  : `Aberta em ${dateBR(item.openedAt).slice(0, 10)}`}
            </Muted>
          </Card>
        </Pressable>
      )}
      ItemSeparatorComponent={() => <View style={{ height: 12 }} />}
    />
  );
}

const st = StyleSheet.create({
  actions: { flexDirection: "row", gap: 10 },
  flex: { flex: 1 },
  list: { flex: 1, backgroundColor: colors.bg },
  content: { padding: 16, paddingBottom: 48, maxWidth: 640, width: "100%", alignSelf: "center" },
  header: { gap: 12, marginBottom: 12 },
  h1: { color: colors.text, fontSize: 26, fontWeight: "800" },
  top: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 8 },
  code: { color: colors.text, fontSize: 17, fontWeight: "700" },
  device: { color: colors.text, fontSize: 15 },
});
