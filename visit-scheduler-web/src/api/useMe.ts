import { fetchJson, useMutation } from "@/api/useApi";
import { AppUser, AppUserCreate, appUserSchema } from "@/schema/user";

export const fetchMe = (): Promise<AppUser> => fetchJson(["me"], appUserSchema);

export const useMe = () => ({
  createMe: useMutation<AppUserCreate>(["me"], {}),
});
