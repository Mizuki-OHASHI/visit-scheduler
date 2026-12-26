import useSWR, { Key, mutate } from "swr";
import useSWRMutation from "swr/mutation";
import { z } from "zod";

import { ApiError } from "@/api/error";
import { fireAuth } from "@/config/firebase";

const getJson = async <T>(url: string, schema: z.ZodType<T>): Promise<T> => {
  const response = await fetch(url, { headers: { ...(await newBearerTokenHeader()) } });
  if (!response.ok) throw new ApiError(response);
  const { data, success, error } = schema.safeParse(await response.json());
  if (success) return data;
  console.error(error);
  throw error;
};

/**
 * データ取得 (フックを使わない場合)
 */
export const fetchJson = <T>(path: string[], schema: z.ZodType<T>): Promise<T> => getJson(joinUrl(path), schema);

/**
 * データ取得フック
 * @description
 * - GET リクエストを送信する
 * - `tye T = z.infer<typeof schema>`
 */
export const useFetch = <T>(path: string[], schema: z.ZodType<T>) => {
  const fetcher = (url: string) => getJson(url, schema);

  const { data, error } = useSWR<T, Error>(newUrl(path), fetcher);
  const refetch = () => mutate<T>(newUrl(path));

  return { data, error, refetch };
};

/**
 * データ取得フック (遅延読み込み)
 * @description
 * - GET リクエストを送信する
 * - `tyoe T = z.infer<typeof schema>`
 * - **データ取得は手動でトリガーする**
 */
export const useDeferredFetch = <T>(path: (string | null)[], schema: z.ZodType<T>) => {
  const fetcher = (url: string) => getJson(url, schema);

  const { data, error, trigger } = useSWRMutation<T, Error, Key>(newUrl(path), fetcher);

  return { data, error, trigger };
};

export type HttpMehtod = "GET" | "POST" | "PUT" | "DELETE";

/**
 * データ更新フック
 * @description
 * - POST, PUT, DELETE リクエストを送信する
 * - `type T = z.infer<typeof schema>`
 * @param path API のエンドポイント (e.g. ["me"])
 * @param schema default null レスポンスのスキーマ
 * @param method default POST リクエストメソッド
 */
export const useMutation = <V = Record<string, never>, T = null>(
  path: string[],
  {
    schema = z.null() as unknown as z.ZodType<T>,
    method = "POST",
    inQuery = false,
  }: {
    schema?: z.ZodType<T>;
    method?: HttpMehtod;
    inQuery?: boolean;
  },
) => {
  const fetcher = async (url: string, { arg }: { arg: { data?: V } | undefined }): Promise<T> => {
    const query = arg?.data && inQuery ? new URLSearchParams(arg.data).toString() : "";
    const urlWithQuery = query ? `${url}?${query}` : url;
    const response = await fetch(urlWithQuery, {
      method,
      headers: {
        ...(await newBearerTokenHeader()),
        "Content-Type": "application/json",
      },
      body: !inQuery ? JSON.stringify(arg?.data) : undefined,
    });

    if (!response.ok) throw new ApiError(response);
    if (response.status === 204) return null as T;
    return schema.parse(await response.json());
  };

  const { data, error, isMutating, trigger, reset } = useSWRMutation<T, Error, Key, { data?: V } | undefined>(
    newUrl(path),
    fetcher,
  );

  return { data, error, isMutating, trigger, reset };
};

const newBearerTokenHeader = async (): Promise<{ Authorization: string }> => {
  const token = await fireAuth.currentUser?.getIdToken();
  if (!token) throw new Error("No token provided");
  return { Authorization: `Bearer ${token}` };
};

const baseUrl = process.env.NEXT_PUBLIC_API_ENDPOINT_ROOT;
const joinUrl = (path: string[]) => [baseUrl, ...path].join("/").replaceAll("//", "/").replace(":/", "://");
const newUrl = (path: (string | null)[]) => (path.every((p) => p !== null) ? joinUrl(path) : null);
