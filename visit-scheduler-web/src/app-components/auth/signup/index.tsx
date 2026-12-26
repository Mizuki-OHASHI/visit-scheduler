import { GoogleAuthProvider, signInWithPopup } from "firebase/auth";
import Link from "next/link";
import { FC, useState } from "react";

import { useMe } from "@/api/useMe";
import AuthTemplate from "@/app-components/auth/template";
import BasicButton from "@/components/button/basic-button";
import BasicInput from "@/components/input/basic-input";
import { fireAuth } from "@/config/firebase";
import { useAuth } from "@/config/user-context";
import { appUserCreateSchema, displayNameSchema } from "@/schema/user";

const provider = new GoogleAuthProvider();

const SignupPage: FC = () => {
  const { authState, reload } = useAuth();
  const { createMe } = useMe();
  const [displayName, setDisplayName] = useState("");

  const googleLoginHandler = async () => {
    try {
      await signInWithPopup(fireAuth, provider);
    } catch (error) {
      console.error(error);
      alert("認証に失敗しました。");
      return;
    }
    const { status } = await reload();
    if (status === "error") alert("サーバーに接続できませんでした。時間をおいて再度お試しください。");
  };

  if (authState.status !== "unregistered")
    return (
      <AuthTemplate
        buttonMessage="Google アカウントで登録"
        onClick={googleLoginHandler}
        linkMessage="ログインはこちら"
        linkPath="/auth/login"
      />
    );

  const { email, userName } = authState;

  const signupHandler = async () => {
    const { data: display_name, error: inputError } = displayNameSchema.safeParse(displayName);
    if (inputError) {
      alert(inputError.issues[0].message);
      return;
    }
    try {
      const data = appUserCreateSchema.parse({ email, user_name: userName, display_name });
      await createMe.trigger({ data });
    } catch (error) {
      console.error(error);
      alert("アカウントの作成に失敗しました。");
      return;
    }
    alert("アカウントを作成しました。");
    // ログイン済みになると VSAuthNProvider がダッシュボードに移動する
    await reload();
  };

  return (
    <div className="flex size-full w-1/2 min-w-96 flex-col items-center justify-center space-y-4">
      <h1>アカウントを作成します。</h1>
      <p>Email</p>
      <div className="h-10 w-full">
        <BasicInput value={email} />
      </div>
      <p>Google アカウント名</p>
      <div className="h-10 w-full">
        <BasicInput value={userName} />
      </div>
      <p>表示名</p>
      <div className="h-10 w-full">
        <BasicInput value={displayName} onChange={setDisplayName} placeholder="表示名" />
      </div>
      <div className="h-16 w-32 pt-4">
        <BasicButton onClick={signupHandler}>登録</BasicButton>
      </div>
      <Link href="/auth/login" className="text-sm underline">
        別のアカウントでログインする
      </Link>
    </div>
  );
};

export default SignupPage;
