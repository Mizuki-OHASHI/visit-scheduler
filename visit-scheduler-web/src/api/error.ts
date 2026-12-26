/**
 * API がエラーを返したことを表す
 * @description API はエラーの内容を本文ではなく `message` ヘッダーで返す
 */
export class ApiError extends Error {
  readonly status: number;

  constructor(response: Response) {
    super(response.headers.get("message") ?? `request failed with status ${response.status}`);
    this.name = "ApiError";
    this.status = response.status;
  }
}
