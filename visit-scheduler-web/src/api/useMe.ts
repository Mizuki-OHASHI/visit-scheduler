import { fetchJson, useMutation } from "@/api/useApi";
import { AppUser, AppUserCreate, appUserSchema, AppUserUpdate } from "@/schema/user";

export const fetchMe = (): Promise<AppUser> => fetchJson(["me"], appUserSchema);

export const useMe = () => ({
  createMe: useMutation<AppUserCreate>(["me"], {}),
  updateMe: useMutation<AppUserUpdate, AppUser>(["me"], { schema: appUserSchema, method: "PUT" }),
});
