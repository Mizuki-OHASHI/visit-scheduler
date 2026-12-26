import Link from "next/link";
import { FC } from "react";

import { useCurrentUser } from "@/config/user-context";

const Header: FC = () => {
  const user = useCurrentUser();

  return (
    <div className="z-10 flex h-16 shrink-0 items-center justify-between border-b border-slate-700 bg-slate-950 px-8 text-white">
      <div className="text-2xl">
        <Link href="/">
          Visit Scheduler
        </Link>
      </div>
      <p className="font-mono">alpha version</p>
      <div>{user?.display_name}</div>
    </div>
  );
};

export default Header;
