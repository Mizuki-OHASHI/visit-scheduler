import { FC, ReactNode } from "react";
import { FaTrash } from "react-icons/fa";

import IconButton from "@/components/button/icon-button";
import { PickedDateWithMembers } from "@/schema/schedule";

type CandidateAreaProps = {
  optCandidate: PickedDateWithMembers;
  children: ReactNode;
  removeThis?: () => void;
};

const CandidateArea: FC<CandidateAreaProps> = ({ optCandidate, children, removeThis }) => {
  return (
    <div className="flex w-full items-center space-x-2 border-b border-slate-700 px-4 py-1">
      <div className="flex w-20 shrink-0 items-center justify-center space-x-2">
        <div>{optCandidate.date.format("M/D")}</div>
        {removeThis && (
          <div>
            <IconButton onClick={removeThis}>
              <FaTrash size={12} color="gray" />
            </IconButton>
          </div>
        )}
      </div>
      <div className="flex grow flex-wrap">{children}</div>
    </div>
  );
};

export default CandidateArea;
