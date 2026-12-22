import { RefreshCw, TriangleAlert } from "lucide-react"

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { extractErrorMessage } from "@/utils"

export function QueryError({
  error,
  onRetry,
  title = "Không tải được dữ liệu",
}: {
  error: Error
  onRetry?: () => void
  title?: string
}) {
  return (
    <Alert variant="destructive">
      <TriangleAlert />
      <AlertTitle>{title}</AlertTitle>
      <AlertDescription>
        <p>{extractErrorMessage(error)}</p>
        {onRetry && (
          <Button
            size="sm"
            variant="outline"
            className="mt-2"
            onClick={onRetry}
          >
            <RefreshCw /> Thử lại
          </Button>
        )}
      </AlertDescription>
    </Alert>
  )
}
