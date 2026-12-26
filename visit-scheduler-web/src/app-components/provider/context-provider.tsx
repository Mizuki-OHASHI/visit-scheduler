"use client";

import { FC, ReactNode } from "react";

import { UserContextProvider } from "@/config/user-context";

const VSContextProvider: FC<{ children: ReactNode }> = ({ children }) => {
  return <UserContextProvider>{children}</UserContextProvider>;
};

export default VSContextProvider;
