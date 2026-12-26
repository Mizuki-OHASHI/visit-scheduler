"use client";

import { onAuthStateChanged } from "firebase/auth";
import { createContext, FC, ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";

import { ApiError } from "@/api/error";
import { fetchMe } from "@/api/useMe";
import { fireAuth } from "@/config/firebase";
import { AppUser } from "@/schema/user";

/**
 * ログイン状態
 * @property loading - 確認中
 * @property signedOut - Google アカウントでログインしていない
 * @property unregistered - Google アカウントでログインしたが、アプリに登録していない
 * @property signedIn - ログイン済み
 * @property error - 通信エラーなどで確認できなかった
 */
export type AuthState =
  | { status: "loading" }
  | { status: "signedOut" }
  | { status: "unregistered"; email: string; userName: string }
  | { status: "signedIn"; user: AppUser }
  | { status: "error" };

type UserContextState = {
  authState: AuthState;
  /** ログイン状態を確認し直す */
  reload: () => Promise<AuthState>;
};

const loadAuthState = async (): Promise<AuthState> => {
  const googleAccount = fireAuth.currentUser;
  if (!googleAccount) return { status: "signedOut" };

  try {
    return { status: "signedIn", user: await fetchMe() };
  } catch (error) {
    // トークンが無効な場合も 401 が返るため、未登録の場合と区別する
    if (error instanceof ApiError && error.status === 401 && error.message !== "invalid token.")
      return {
        status: "unregistered",
        email: googleAccount.email ?? "",
        userName: googleAccount.displayName ?? "",
      };
    console.error(error);
    return { status: "error" };
  }
};

const UserStateContext = createContext<UserContextState | null>(null);

export const UserContextProvider: FC<{ children: ReactNode }> = ({ children }) => {
  const [authState, setAuthState] = useState<AuthState>({ status: "loading" });
  const latestRequest = useRef(0);

  const reload = useCallback(async () => {
    const request = ++latestRequest.current;
    const state = await loadAuthState();
    // アカウントを切り替えた直後などに、古い結果で上書きしない
    if (request === latestRequest.current) setAuthState(state);
    return state;
  }, []);

  useEffect(() => onAuthStateChanged(fireAuth, () => void reload()), [reload]);

  const value = useMemo(() => ({ authState, reload }), [authState, reload]);
  return <UserStateContext.Provider value={value}>{children}</UserStateContext.Provider>;
};

export const useAuth = (): UserContextState => {
  const state = useContext(UserStateContext);
  if (!state) throw new Error("useAuth must be used within UserContextProvider");
  return state;
};

export const useCurrentUser = (): AppUser | null => {
  const { authState } = useAuth();
  return authState.status === "signedIn" ? authState.user : null;
};
