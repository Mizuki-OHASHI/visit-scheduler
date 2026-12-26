"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { ReactNode, useEffect } from "react";

import { useAuth } from "@/config/user-context";

/**
 * ログイン状態に応じて画面を出し分ける
 * - ログイン・新規登録の画面は、ログインしていなくても表示する
 * - 開発者ページは dev だけが表示できる
 */
const VSAuthNProvider = ({ children }: { children: ReactNode }) => {
  const { authState, reload } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const isAuthPage = pathname.startsWith("/auth");
  const isForbidden =
    authState.status === "signedIn" && pathname.startsWith("/dev") && authState.user.role !== "dev";

  const redirectTo =
    authState.status === "signedIn" && (isAuthPage || isForbidden)
      ? "/"
      : authState.status === "unregistered" && !isAuthPage
        ? "/auth/signup"
        : null;

  useEffect(() => {
    if (redirectTo) router.replace(redirectTo);
  }, [redirectTo, router]);

  if (isAuthPage || (authState.status === "signedIn" && !isForbidden)) return <>{children}</>;

  return (
    <div className="flex h-screen w-screen flex-col items-center justify-center space-y-4">
      {authState.status === "signedOut" && (
        <Link href="/auth/login" className="underline">
          ログイン
        </Link>
      )}
      {authState.status === "error" && (
        <>
          <p>サーバーに接続できませんでした。</p>
          <button onClick={reload} className="underline">
            再試行
          </button>
        </>
      )}
      {(authState.status === "loading" || redirectTo) && <p className="text-slate-500">読み込み中...</p>}
    </div>
  );
};

export default VSAuthNProvider;
