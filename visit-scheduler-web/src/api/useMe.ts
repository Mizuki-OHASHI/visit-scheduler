import { useMutation, useDeferredFetch } from "@/api/useApi";
import { AppUser, AppUserCreate, appUserSchema } from "@/schema/user";

export const useMe = () => ({
  fetchMe: useDeferredFetch<AppUser>(["me"], appUserSchema),
  createMe: useMutation<AppUserCreate>(["me"], {}),
});
