import cn from "classnames";
import { FC } from "react";

import { VisitUser } from "@/schema/user";

type VisitUserCardProps = {
  visitUser: VisitUser;
  onClick?: () => void;
};

const VisitUserCard: FC<VisitUserCardProps> = ({ visitUser, onClick }) => {
  return (
    <div
      className={cn(
        "m-0.5 flex h-5 min-w-24 items-center justify-start rounded-xl px-1 text-sm",
        visitUser.driver_level === "unable" ? "bg-slate-700" : "bg-slate-400 text-slate-900",
      )}
      onClick={onClick}
    >
      <div className="flex size-4 items-center justify-center rounded-full bg-slate-900 text-xs text-slate-100">
        {visitUser.entry_cohort}
      </div>
      <div className="grow text-center">{visitUser.name}</div>
    </div>
  );
};

export default VisitUserCard;
