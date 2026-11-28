import { accessToken } from "$lib/stores/auth";
import { navigate } from "../../router";
import { request } from "./client";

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
