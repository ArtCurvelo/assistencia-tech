// Assistência TECH — aplicativo do cliente (change add-mobile-client-app).
// Navegação simples por estado: entrar → minhas ordens → ordem, e a tela de avisos.

import { StatusBar } from "expo-status-bar";
import { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, Pressable, SafeAreaView, StyleSheet, Text, View } from "react-native";
import { DemoSource } from "./src/api/demo";
import { SessionExpiredError, XanoSource, login, signup } from "./src/api/xano";
import { LoginScreen } from "./src/screens/LoginScreen";
import { NoticesScreen } from "./src/screens/NoticesScreen";
import { OrderScreen } from "./src/screens/OrderScreen";
import { OrdersScreen } from "./src/screens/OrdersScreen";
import { SignupScreen } from "./src/screens/SignupScreen";
import { clearToken, loadToken, saveToken } from "./src/session";
import { colors } from "./src/theme";
import type { DataSource, Notice, Order } from "./src/types";

type Screen = { name: "orders" } | { name: "order"; order: Order } | { name: "notices" };

export default function App() {
  const [booting, setBooting] = useState(true);
  const [source, setSource] = useState<DataSource | null>(null);
  const [loginMessage, setLoginMessage] = useState("");
  const [signingUp, setSigningUp] = useState(false);
  const [screen, setScreen] = useState<Screen>({ name: "orders" });
  const [name, setName] = useState("");
  const [orders, setOrders] = useState<Order[]>([]);
  const [notices, setNotices] = useState<Notice[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    loadToken()
      .then((token) => token && setSource(new XanoSource(token)))
      .finally(() => setBooting(false));
  }, []);

  const logout = useCallback(async (message = "") => {
    if (source && !source.demo) await clearToken();
    setSource(null);
    setOrders([]);
    setNotices([]);
    setScreen({ name: "orders" });
    setLoginMessage(message);
    setSigningUp(false);
  }, [source]);

  /** Mensagem para a tela; token recusado encerra a sessão. */
  const explain = useCallback((e: unknown): string => {
    if (e instanceof SessionExpiredError) {
      logout(e.message);
      return e.message;
    }
    return e instanceof Error ? e.message : "Algo deu errado. Tente de novo.";
  }, [logout]);

  const loadOrders = useCallback(async () => {
    if (!source) return [];
    setLoading(true);
    setError("");
    try {
      const list = await source.orders();
      setOrders(list);
      return list;
    } catch (e) {
      setError(explain(e));
      return [];
    } finally {
      setLoading(false);
    }
  }, [source, explain]);

  const loadNotices = useCallback(async () => {
    if (!source) return;
    try {
      setNotices(await source.notices());
    } catch (e) {
      setError(explain(e));
    }
  }, [source, explain]);

  useEffect(() => {
    if (!source) return;
    source.account().then((a) => setName(a.name)).catch(explain);
    // Em sequência, sem consultas periódicas: o Xano gratuito limita as requisições.
    loadOrders().then(loadNotices);
  }, [source]); // eslint-disable-line react-hooks/exhaustive-deps

  if (booting) {
    return (
      <View style={[st.root, st.center]}>
        <ActivityIndicator color={colors.green} />
      </View>
    );
  }

  if (!source && signingUp) {
    return (
      <SafeAreaView style={st.root}>
        <StatusBar style="light" />
        <SignupScreen
          onBack={() => setSigningUp(false)}
          onSignup={async (form) => {
            const token = await signup(form);
            await saveToken(token);
            setLoginMessage("");
            setSigningUp(false);
            setSource(new XanoSource(token));
          }}
        />
      </SafeAreaView>
    );
  }

  if (!source) {
    return (
      <SafeAreaView style={st.root}>
        <StatusBar style="light" />
        <LoginScreen
          message={loginMessage}
          onDemo={() => setSource(new DemoSource())}
          onSignup={() => setSigningUp(true)}
          onLogin={async (email, password) => {
            const token = await login(email, password);
            await saveToken(token);
            setLoginMessage("");
            setSource(new XanoSource(token));
          }}
        />
      </SafeAreaView>
    );
  }

  const unread = notices.filter((n) => !n.read).length;

  async function openNotice(n: Notice) {
    try {
      if (!n.read) await source!.markRead(n.id);
    } catch (e) {
      setError(explain(e));
    }
    await loadNotices();
    const order = orders.find((o) => o.code === n.orderCode);
    if (order) setScreen({ name: "order", order });
  }

  return (
    <SafeAreaView style={st.root}>
      <StatusBar style="light" />
      <View style={st.bar}>
        {screen.name === "orders" ? (
          <View style={st.flex}>
            <Text style={st.brand}>Assistência TECH</Text>
            <Text style={st.who} numberOfLines={1}>{source.demo ? "Demonstração · dados fictícios" : name}</Text>
          </View>
        ) : (
          <Pressable accessibilityRole="button" accessibilityLabel="Voltar para Minhas ordens" onPress={() => setScreen({ name: "orders" })} style={st.flex}>
            <Text style={st.back}>‹ Minhas ordens</Text>
          </Pressable>
        )}
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={unread ? `Avisos: ${unread} não lidos` : "Avisos"}
          onPress={() => {
            setScreen({ name: "notices" });
            loadNotices();
          }}
          style={st.bell}
        >
          <Text style={st.bellIcon}>🔔</Text>
          {unread > 0 && (
            <View style={st.badge}>
              <Text style={st.badgeText}>{unread > 9 ? "9+" : unread}</Text>
            </View>
          )}
        </Pressable>
        <Pressable accessibilityRole="button" accessibilityLabel="Sair" onPress={() => logout()} style={st.exit}>
          <Text style={st.exitText}>Sair</Text>
        </Pressable>
      </View>

      {screen.name === "orders" && (
        <OrdersScreen orders={orders} loading={loading} error={error} onRefresh={loadOrders}
          onOpen={(order) => setScreen({ name: "order", order })} />
      )}
      {screen.name === "order" && (
        <OrderScreen
          key={screen.order.id}
          source={source}
          order={screen.order}
          onError={explain}
          onChanged={async () => {
            const list = await loadOrders();
            loadNotices();
            return list.find((o) => o.id === screen.order.id);
          }}
        />
      )}
      {screen.name === "notices" && (
        <NoticesScreen notices={notices} loading={loading} error={error} onRefresh={loadNotices} onOpen={openNotice}
          onReadAll={async () => {
            try {
              await source.markRead();
            } catch (e) {
              setError(explain(e));
            }
            loadNotices();
          }} />
      )}
    </SafeAreaView>
  );
}

const st = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.bg },
  center: { alignItems: "center", justifyContent: "center" },
  flex: { flex: 1 },
  bar: { flexDirection: "row", alignItems: "center", gap: 8, paddingHorizontal: 16, paddingTop: 40, paddingBottom: 12, borderBottomWidth: 1, borderBottomColor: colors.cardBorder },
  brand: { color: colors.green, fontSize: 13, fontWeight: "800", letterSpacing: 1.5, textTransform: "uppercase" },
  who: { color: colors.text, fontSize: 16, fontWeight: "600" },
  back: { color: colors.green, fontSize: 17, fontWeight: "700", paddingVertical: 8 },
  bell: { width: 44, height: 44, alignItems: "center", justifyContent: "center" },
  bellIcon: { fontSize: 22 },
  badge: { position: "absolute", top: 4, right: 2, minWidth: 18, height: 18, borderRadius: 9, backgroundColor: colors.green, alignItems: "center", justifyContent: "center", paddingHorizontal: 4 },
  badgeText: { color: colors.bg, fontSize: 11, fontWeight: "800" },
  exit: { paddingHorizontal: 10, paddingVertical: 8 },
  exitText: { color: colors.muted, fontSize: 15, fontWeight: "600" },
});
