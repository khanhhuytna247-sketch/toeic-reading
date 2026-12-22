import { TriangleAlert, XCircle } from "lucide-react"

export type Issue = {
  line?: number | null
  question?: number | null
  message: string
}

/** Import errors / warnings with the DOCX paragraph number. */
export function IssueList({
  issues,
  tone,
}: {
  issues: Issue[]
  tone: "error" | "warning"
}) {
  return (
    <ul className="mt-2 max-h-80 space-y-1 overflow-auto text-sm">
      {issues.map((issue, i) => (
        <li key={`${issue.line}-${i}`} className="flex gap-2">
          {tone === "error" ? (
            <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-destructive" />
          ) : (
            <TriangleAlert className="mt-0.5 h-4 w-4 shrink-0 text-amber-500" />
          )}
          <span>
            {issue.line ? (
              <span className="font-mono text-muted-foreground">
                Đoạn {issue.line}:{" "}
              </span>
            ) : null}
            {issue.question ? (
              <span className="text-muted-foreground">
                (câu {issue.question}){" "}
              </span>
            ) : null}
            {issue.message}
          </span>
        </li>
      ))}
    </ul>
  )
}
