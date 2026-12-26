import { z } from "zod";

import { dateSchema, datetimeSchema } from "@/lib/datetime";
import { naturalNumberSchema } from "@/schema/common";
import { driverLevelSchema, genderSchema, scheduleStatusSchema, userRoleSchema } from "@/schema/enum";
import { appUserIdSchema, taskIdSchema, visitUserIdSchema } from "@/schema/id";

////////////////////// AppUser ////////////////////////

// 入力時のみの制限 (保存済みのユーザーを読み込めなくなるため、appUserSchema には適用しない)
export const displayNameSchema = z
  .string()
  .trim()
  .min(1, "表示名を入力してください。")
  .max(30, "表示名は 30 文字以内で入力してください。");

export const appUserCreateSchema = z.object({
  user_name: z.string(),
  display_name: displayNameSchema,
  email: z.email(),
});

export type AppUserCreate = z.infer<typeof appUserCreateSchema>;

/** 本人が変更できる項目 */
export const appUserUpdateSchema = appUserCreateSchema.pick({ display_name: true });

export type AppUserUpdate = z.infer<typeof appUserUpdateSchema>;

export const appUserSchema = appUserCreateSchema.extend({
  display_name: z.string(),
  role: userRoleSchema,
  id: appUserIdSchema,
  created_at: datetimeSchema,
});

export type AppUser = z.infer<typeof appUserSchema>;

////////////////////// Visit User ////////////////////////

export const visitUserSchema = z.object({
  id: visitUserIdSchema,
  name: z.string(),
  last_visit: datetimeSchema,
  entry_cohort: naturalNumberSchema,
  gender: genderSchema,
  driver_level: driverLevelSchema,
  responsible_tasks: z.array(taskIdSchema),
  app_user_id: appUserIdSchema
    .nullable()
    .optional()
    .transform((v) => v ?? null),
  created_at: datetimeSchema,
});

export type VisitUser = z.infer<typeof visitUserSchema>;

export const VisitUserScheduleSchema = z.object({
  candidate: dateSchema,
  status: scheduleStatusSchema,
});

export type VisitUserSchedule = z.infer<typeof VisitUserScheduleSchema>;

export const visitUserWithScheduleSchema = visitUserSchema.extend({
  schedules: z.array(VisitUserScheduleSchema),
});

export type VisitUserWithSchedule = z.infer<typeof visitUserWithScheduleSchema>;

////////////////////// Sync Visit User Result ////////////////////////

export const syncVisitUserResultSchema = z.object({
  added: z.number(),
  updated: z.number(),
});

export type SyncVisitUserResult = z.infer<typeof syncVisitUserResultSchema>;
