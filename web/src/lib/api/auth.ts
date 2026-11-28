import { accessToken } from "$lib/stores/auth";
import { navigate } from "../../router";
import { request } from "./client";
import type { components } from "./schema";

type Token = components["schemas"]["Token"];
type UserRead = components["schemas"]["UserRead"];
type UserCreate = components["schemas"]["UserCreate"];

export async function logout() {
  try {
    await request<void>("POST", "/auth/logout");
  } catch {
    // server is not accessible or token is invalid
  } finally {
    accessToken.set(null);
    navigate("/login");
  }
}

export function register(email: string, password: string) {
  const body: UserCreate = { email, password };
  return request<UserRead>("POST", "/auth/register", body);
}

export async function login(email: string, password: string) {
  const form = new URLSearchParams({ username: email, password });
  const data = await request<Token>("POST", "/auth/login", form);
  accessToken.set(data.access_token);
}
