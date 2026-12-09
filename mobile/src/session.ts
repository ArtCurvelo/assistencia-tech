// Token no armazenamento seguro do aparelho (Keychain no iPhone, Keystore no Android).
// No navegador, usado só para testes, o token fica apenas na memória. A senha nunca é guardada.

import { Platform } from "react-native";
import * as SecureStore from "expo-secure-store";

const KEY = "atech_token";
let memory: string | null = null;
const web = Platform.OS === "web";

export async function loadToken(): Promise<string | null> {
  return web ? memory : SecureStore.getItemAsync(KEY);
}

export async function saveToken(token: string): Promise<void> {
  if (web) memory = token;
  else await SecureStore.setItemAsync(KEY, token);
}

export async function clearToken(): Promise<void> {
  if (web) memory = null;
  else await SecureStore.deleteItemAsync(KEY);
}
