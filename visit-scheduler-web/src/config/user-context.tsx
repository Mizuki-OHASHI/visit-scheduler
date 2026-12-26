"use client";

import { createContext, Dispatch, FC, ReactNode, SetStateAction, useContext, useMemo, useState } from "react";

import { useMe } from "@/api/useMe";
import { AppUser } from "@/schema/user";

/**
 * ログイン中のユーザー (未ログインの場合は null)
 */
export type UserContext = ReturnType<typeof useMe> | null;

type UserContextState = {
  userCtx: UserContext;
  setUserCtx: Dispatch<SetStateAction<UserContext>>;
};

const UserStateContext = createContext<UserContextState | null>(null);

export const UserContextProvider: FC<{ children: ReactNode }> = ({ children }) => {
  const [userCtx, setUserCtx] = useState<UserContext>(null);
  const value = useMemo(() => ({ userCtx, setUserCtx }), [userCtx]);
  return <UserStateContext.Provider value={value}>{children}</UserStateContext.Provider>;
};

export const useUserContext = (): UserContextState => {
  const state = useContext(UserStateContext);
  if (!state) throw new Error("useUserContext must be used within UserContextProvider");
  return state;
};

export const useCurrentUser = (): AppUser | null => useUserContext().userCtx?.fetchMe.data ?? null;
