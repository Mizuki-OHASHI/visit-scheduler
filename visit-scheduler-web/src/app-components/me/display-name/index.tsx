import { FC, FormEvent, useState } from "react";

import { useMe } from "@/api/useMe";
import BasicInput from "@/components/input/basic-input";
import { useAuth } from "@/config/user-context";
import { displayNameSchema } from "@/schema/user";

const linkClassName = "shrink-0 text-sm text-blue-400 hover:underline disabled:opacity-50";

const DisplayName: FC<{ displayName: string }> = ({ displayName }) => {
  const { reload } = useAuth();
  const { updateMe } = useMe();
  // null: 編集していない
  const [draft, setDraft] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  if (draft === null)
    return (
      <div className="flex items-center space-x-4">
        <span>{displayName}</span>
        <button onClick={() => setDraft(displayName)} className={linkClassName}>
          編集
        </button>
      </div>
    );

  const saveHandler = async (e: FormEvent) => {
    e.preventDefault();
    if (isSaving) return;

    const { data: display_name, error: inputError } = displayNameSchema.safeParse(draft);
    if (inputError) {
      alert(inputError.issues[0].message);
      return;
    }

    setIsSaving(true);
    try {
      if (display_name !== displayName) {
        await updateMe.trigger({ data: { display_name } });
        // ヘッダーなど、ほかの場所の表示名も更新する
        await reload();
      }
      setDraft(null);
    } catch (error) {
      console.error(error);
      alert("表示名の保存に失敗しました。");
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <form onSubmit={saveHandler} className="flex flex-wrap items-center gap-x-4 gap-y-2">
      <div className="h-10 w-full sm:w-60">
        <BasicInput value={draft} onChange={setDraft} placeholder="表示名" />
      </div>
      <div className="flex shrink-0 space-x-4">
        <button type="submit" disabled={isSaving} className={linkClassName}>
          保存
        </button>
        <button type="button" onClick={() => setDraft(null)} disabled={isSaving} className={linkClassName}>
          キャンセル
        </button>
      </div>
    </form>
  );
};

export default DisplayName;
