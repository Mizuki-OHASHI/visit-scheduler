import { GoogleAuthProvider, signInWithPopup } from "firebase/auth";
import { useRouter } from "next/navigation";
import { FC } from "react";

import AuthTemplate from "@/app-components/auth/template";
import { fireAuth } from "@/config/firebase";
import { useAuth } from "@/config/user-context";

const LoginPage: FC = () => {
  const router = useRouter();
  const { authState, reload } = useAuth();

  const loginHandler = async () => {
    const provider = new GoogleAuthProvider();
    // 未登録のアカウントでログインしている場合は、別のアカウントを選べるようにする
    if (authState.status === "unregistered") provider.setCustomParameters({ prompt: "select_account" });

    try {
      await signInWithPopup(fireAuth, provider);
    } catch (error) {
      console.error(error);
      alert("ログインに失敗しました。");
      return;
    }

    // ログイン済みになった場合は VSAuthNProvider がダッシュボードに移動する
    const { status } = await reload();
    if (status === "unregistered") router.push("/auth/signup");
    if (status === "error") alert("サーバーに接続できませんでした。時間をおいて再度お試しください。");
  };

  return (
    <AuthTemplate
      buttonMessage="Google アカウントでログイン"
      onClick={loginHandler}
      linkMessage="新規登録はこちら"
      linkPath="/auth/signup"
    />
  );
};

export default LoginPage;
