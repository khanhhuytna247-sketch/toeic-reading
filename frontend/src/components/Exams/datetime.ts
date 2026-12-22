/** <input type="datetime-local"> value (local time) from an ISO string. */
export function toLocalInput(iso?: string | null): string {
  if (!iso) return ""
  const d = new Date(iso)
  const pad = (n: number) => String(n).padStart(2, "0")
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

/** ISO string (UTC) from a datetime-local value, or null when empty. */
export function fromLocalInput(value: string): string | null {
  return value ? new Date(value).toISOString() : null
}

export function formatDateTime(value?: string | null): string {
  return value ? new Date(value).toLocaleString("vi-VN") : "—"
}

export const statusLabel: Record<string, string> = {
  DRAFT: "Nháp",
  PUBLISHED: "Đã xuất bản",
  CLOSED: "Đã đóng",
  ARCHIVED: "Lưu trữ",
}
