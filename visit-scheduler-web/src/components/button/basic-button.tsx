import cn from "classnames";
import { FC, ReactNode } from "react";

import { ComponentSize } from "@/components/props-types";

type BasicButtonProps = {
  onClick: () => void;
  children: ReactNode;
  size?: ComponentSize;
  disabled?: boolean;
};
const BasicButton: FC<BasicButtonProps> = ({ children, onClick, size = "md", disabled }) => {
  return (
    <button
      onClick={() => !disabled && onClick()}
      className={cn("size-full rounded-xl border border-slate-700", {
        "size-12": size === "sm",
        "size-16": size === "md",
        "size-20": size === "lg",
        "hover:bg-slate-100/5": !disabled,
      })}
    >
      {children}
    </button>
  );
};

export default BasicButton;
