import { useQuery } from "@tanstack/react-query"
import axios from "axios"
import { ImageOff } from "lucide-react"
import { useEffect, useMemo } from "react"

import { Skeleton } from "@/components/ui/skeleton"

/**
 * Picture served by the API (image_url of a passage / preview). The URL needs
 * the bearer token, so it is fetched with axios and shown from a blob URL.
 */
export function AuthImage({ url, alt }: { url: string; alt: string }) {
  const { data, isPending, isError } = useQuery({
    queryKey: ["auth-image", url],
    queryFn: async () => {
      const res = await axios.get<Blob>(
        `${import.meta.env.VITE_API_URL ?? ""}${url}`,
        {
          responseType: "blob",
          headers: {
            Authorization: `Bearer ${localStorage.getItem("access_token") ?? ""}`,
          },
        },
      )
      return res.data
    },
    staleTime: Number.POSITIVE_INFINITY,
    retry: 1,
  })
  const src = useMemo(() => (data ? URL.createObjectURL(data) : null), [data])
  useEffect(
    () => () => {
      if (src) URL.revokeObjectURL(src)
    },
    [src],
  )

  if (isPending) return <Skeleton className="h-48 w-full max-w-xl" />
  if (isError || !src)
    return (
      <div className="flex items-center gap-2 rounded-md border border-dashed p-4 text-sm text-muted-foreground">
        <ImageOff className="h-4 w-4" /> Không tải được hình ảnh
      </div>
    )
  return (
    <img
      src={src}
      alt={alt}
      className="max-h-[480px] max-w-full rounded-md border bg-white object-contain"
    />
  )
}
