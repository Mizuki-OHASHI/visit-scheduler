import { FC, ReactNode } from "react";

import DisplayName from "#/me/display-name";
import { useCurrentUser } from "@/config/user-context";
import { userRoleJa } from "@/schema/enum";

const Row: FC<{ label: string; children: ReactNode }> = ({ label, children }) => (
  <div className="flex min-h-10 w-full items-center">
    <div className="w-1/3 shrink-0">{label}</div>
    <div className="min-w-0 grow break-all">{children}</div>
  </div>
);

const MyPage: FC = () => {
  const user = useCurrentUser();

  if (!user) return null;

  return (
    <div className="flex w-full flex-col items-center space-y-2 p-8 pb-16 lg:w-3/4">
      <Row label="ユーザー名">{user.user_name}</Row>
      <Row label="表示名">
        <DisplayName displayName={user.display_name} />
      </Row>
      <Row label="email">{user.email}</Row>
      <Row label="ロール">{userRoleJa(user.role)}</Row>
    </div>
  );
};

export default MyPage;
