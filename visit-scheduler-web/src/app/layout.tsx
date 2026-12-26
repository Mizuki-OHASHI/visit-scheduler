import cn from "classnames";
import { Metadata } from "next";
import { ReactNode } from "react";

import "@/styles/globals.css";
import Layout from "@/app-components/layout";
import VSAuthNProvider from "@/app-components/provider/authentication-provider";
import VSContextProvider from "@/app-components/provider/context-provider";
import { zenKakuGothicAntique, robotoMono } from "@/config/font";

export const metadata: Metadata = {
  title: "訪問組みアプリ",
  description: "訪問組みアプリ",
};

const RootLayout = ({ children }: Readonly<{ children: ReactNode }>) => {
  return (
    <html lang="ja">
      <body className={cn(zenKakuGothicAntique.className, robotoMono.variable)}>
        <VSContextProvider>
          <VSAuthNProvider>
            <Layout>{children}</Layout>
          </VSAuthNProvider>
        </VSContextProvider>
      </body>
    </html>
  );
};

export default RootLayout;
