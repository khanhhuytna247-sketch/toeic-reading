import { useMutation, useQueryClient } from "@tanstack/react-query"
import { createFileRoute, Link } from "@tanstack/react-router"
import { AxiosError } from "axios"
import {
  CheckCircle2,
  Clock,
  FileText,
  FileUp,
  ImageIcon,
  Loader2,
  RotateCcw,
  XCircle,
} from "lucide-react"
import { useRef, useState } from "react"

import {
  type ExamImportResult,
  ExamsService,
  type ImportPreview,
  type PreviewQuestion,
} from "@/client"
import { PageHeader } from "@/components/Common/PageHeader"
import { AuthImage } from "@/components/Exams/AuthImage"
import { ConfirmDialog } from "@/components/Exams/ConfirmDialog"
import { formatDateTime } from "@/components/Exams/datetime"
import { type Issue, IssueList } from "@/components/Exams/IssueList"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

export const Route = createFileRoute("/_layout/exams/import")({
  component: ImportExam,
  head: () => ({ meta: [{ title: "Import đề thi - TOEIC Reading" }] }),
})

const MAX_BYTES = 10 * 1024 * 1024

type Failure = { message: string; errors: Issue[]; warnings: Issue[] }

function toFailure(err: unknown): Failure {
  if (err instanceof AxiosError) {
    const detail = (err.response?.data as { detail?: unknown })?.detail
    if (detail && typeof detail === "object" && "errors" in detail) {
      return detail as Failure
    }
    if (typeof detail === "string")
      return { message: detail, errors: [], warnings: [] }
    if (Array.isArray(detail))
      return {
        message: "Dữ liệu gửi lên không hợp lệ",
        errors: detail.map((d) => ({ message: String(d.msg) })),
        warnings: [],
      }
    if (!err.response)
      return {
        message: "Không kết nối được máy chủ. Kiểm tra mạng rồi thử lại.",
        errors: [],
        warnings: [],
      }
    return { message: err.message, errors: [], warnings: [] }
  }
  return { message: "Có lỗi xảy ra", errors: [], warnings: [] }
}

function PreviewQuestionView({ q }: { q: PreviewQuestion }) {
  return (
    <div className="rounded-md border p-3">
      <p className="font-medium">
        <span className="mr-2 text-primary">{q.question_number}.</span>
        {q.stem ?? (
          <span className="italic text-muted-foreground">
            (Chỗ trống trong đoạn văn)
          </span>
        )}
      </p>
      <ul className="mt-2 grid gap-1 sm:grid-cols-2">
        {q.options.map((o) => (
          <li
            key={o.label}
            className={`rounded px-2 py-1 text-sm ${o.label === q.answer ? "bg-green-100 font-semibold text-green-800 dark:bg-green-950 dark:text-green-300" : ""}`}
          >
            ({o.label}) {o.content}
          </li>
        ))}
      </ul>
      {q.hint && (
        <p className="mt-2 text-sm italic text-muted-foreground">
          Gợi ý: {q.hint}
        </p>
      )}
      {!q.shuffle_options && (
        <p className="mt-1 text-xs text-muted-foreground">
          Không hoán vị đáp án
        </p>
      )}
    </div>
  )
}

function PreviewView({ preview }: { preview: ImportPreview }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>2. Kiểm tra nội dung trước khi lưu</CardTitle>
        <CardDescription>
          Chưa có dữ liệu nào được tạo. Đáp án đúng được tô xanh.
        </CardDescription>
        <div className="flex flex-wrap gap-2 pt-2 text-sm">
          <Badge>{preview.title}</Badge>
          <Badge variant="outline">{preview.total_questions} câu</Badge>
          <Badge variant="outline">{preview.duration_minutes} phút</Badge>
          {preview.parts.map((p) => (
            <Badge key={p.part_number} variant="outline">
              Part {p.part_number}: {p.question_count} câu
            </Badge>
          ))}
          <Badge variant="outline">
            <ImageIcon /> {preview.image_count} ảnh
          </Badge>
          <Badge variant="outline">
            Hoán vị câu: {preview.shuffle_questions ? "Có" : "Không"}
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {preview.warnings.length > 0 && (
          <Alert>
            <AlertTitle>Cảnh báo ({preview.warnings.length})</AlertTitle>
            <AlertDescription>
              <IssueList issues={preview.warnings} tone="warning" />
            </AlertDescription>
          </Alert>
        )}
        <Tabs defaultValue={String(preview.parts[0]?.part_number ?? 5)}>
          <TabsList>
            {preview.parts.map((p) => (
              <TabsTrigger key={p.part_number} value={String(p.part_number)}>
                Part {p.part_number}
              </TabsTrigger>
            ))}
          </TabsList>
          {preview.parts.map((p) => (
            <TabsContent
              key={p.part_number}
              value={String(p.part_number)}
              className="space-y-4"
            >
              {p.directions && (
                <p className="text-sm italic text-muted-foreground">
                  {p.directions}
                </p>
              )}
              {p.groups.map((g) => (
                <div
                  key={`${g.question_from}-${g.question_to}`}
                  className="space-y-3 rounded-lg border p-4"
                >
                  <p className="text-xs font-semibold uppercase text-muted-foreground">
                    {g.group_type} · Câu {g.question_from}
                    {g.question_to !== g.question_from && `–${g.question_to}`}
                    {!g.allow_shuffle && " · không hoán vị"}
                  </p>
                  {g.instruction && (
                    <p className="font-medium">{g.instruction}</p>
                  )}
                  {g.passages.map((ps, i) => (
                    <div
                      key={`${ps.title}-${i}`}
                      className="space-y-2 rounded-md bg-muted/60 p-4"
                    >
                      {ps.title && (
                        <p className="text-xs font-semibold uppercase text-muted-foreground">
                          {ps.title}
                        </p>
                      )}
                      {ps.content && (
                        <p className="whitespace-pre-line text-sm leading-relaxed">
                          {ps.content}
                        </p>
                      )}
                      {ps.image_url && (
                        <AuthImage
                          url={ps.image_url}
                          alt={ps.title ?? "Hình bài đọc"}
                        />
                      )}
                    </div>
                  ))}
                  {g.questions.map((q) => (
                    <PreviewQuestionView key={q.question_number} q={q} />
                  ))}
                </div>
              ))}
            </TabsContent>
          ))}
        </Tabs>
      </CardContent>
    </Card>
  )
}

function ImportExam() {
  const inputRef = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<ImportPreview | null>(null)
  const [success, setSuccess] = useState<ExamImportResult | null>(null)
  const [failure, setFailure] = useState<Failure | null>(null)
  const [confirming, setConfirming] = useState(false)
  const queryClient = useQueryClient()

  const reset = () => {
    setFile(null)
    setPreview(null)
    setSuccess(null)
    setFailure(null)
    if (inputRef.current) inputRef.current.value = ""
  }

  const check = useMutation({
    mutationFn: async (f: File) =>
      (await ExamsService.previewImport({ body: { file: f } })).data,
    onMutate: () => {
      setPreview(null)
      setSuccess(null)
      setFailure(null)
    },
    onSuccess: setPreview,
    onError: (err) => setFailure(toFailure(err)),
  })

  const save = useMutation({
    mutationFn: async (p: ImportPreview) =>
      (
        await ExamsService.confirmImport({
          body: { preview_id: p.preview_id, checksum: p.checksum },
        })
      ).data,
    onSuccess: (data) => {
      setConfirming(false)
      setSuccess(data)
      setPreview(null)
      queryClient.invalidateQueries({ queryKey: ["exams"] })
    },
    onError: (err) => {
      setConfirming(false)
      setFailure(toFailure(err))
    },
  })

  const pick = (f: File | undefined) => {
    reset()
    if (!f) return
    if (!f.name.toLowerCase().endsWith(".docx")) {
      setFailure({
        message: "Chỉ chấp nhận file .docx",
        errors: [],
        warnings: [],
      })
      return
    }
    if (f.size > MAX_BYTES) {
      setFailure({
        message: "File quá lớn (tối đa 10 MB)",
        errors: [],
        warnings: [],
      })
      return
    }
    setFile(f)
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        crumbs={[{ label: "Đề thi", to: "/exams" }, { label: "Import đề thi" }]}
        title="Import đề thi"
        description="Bước 1 kiểm tra file và hiển thị nội dung; đề chỉ được tạo khi bạn xác nhận ở bước 2. File phải dùng bộ thẻ [MSSV_...] (xem docs/docx-format/TAGS.md); ảnh được lấy trực tiếp từ file Word."
      />

      <Card>
        <CardHeader>
          <CardTitle>1. Chọn file và kiểm tra</CardTitle>
          <CardDescription>Chỉ chấp nhận .docx, tối đa 10 MB</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault()
              pick(e.dataTransfer.files[0])
            }}
            disabled={check.isPending || save.isPending}
            className="flex flex-col items-center justify-center gap-2 rounded-lg border-2 border-dashed p-10 text-center transition hover:bg-muted/50"
          >
            <FileUp className="h-10 w-10 text-muted-foreground" />
            <span className="font-medium">
              Bấm để chọn file hoặc kéo thả vào đây
            </span>
          </button>
          <input
            ref={inputRef}
            type="file"
            accept=".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            className="hidden"
            data-testid="docx-input"
            onChange={(e) => pick(e.target.files?.[0])}
          />
          {file && (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border p-3">
              <div className="flex items-center gap-2">
                <FileText className="h-5 w-5 text-primary" />
                <span className="font-medium">{file.name}</span>
                <span className="text-sm text-muted-foreground">
                  ({(file.size / 1024).toFixed(1)} KB)
                </span>
              </div>
              <div className="flex gap-2">
                <Button variant="outline" onClick={reset}>
                  <RotateCcw /> Chọn file khác
                </Button>
                <Button
                  onClick={() => check.mutate(file)}
                  disabled={check.isPending || !!preview}
                >
                  {check.isPending ? (
                    <Loader2 className="animate-spin" />
                  ) : (
                    <FileUp />
                  )}
                  {check.isPending ? "Đang kiểm tra..." : "Kiểm tra file"}
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {failure && (
        <Alert variant="destructive">
          <XCircle />
          <AlertTitle>{failure.message}</AlertTitle>
          <AlertDescription>
            {failure.errors.length > 0 && (
              <IssueList issues={failure.errors} tone="error" />
            )}
            {failure.warnings.length > 0 && (
              <>
                <p className="mt-3 font-medium">Cảnh báo:</p>
                <IssueList issues={failure.warnings} tone="warning" />
              </>
            )}
          </AlertDescription>
        </Alert>
      )}

      {preview && (
        <>
          <PreviewView preview={preview} />
          <div className="sticky bottom-4 flex flex-wrap items-center justify-between gap-3 rounded-lg border bg-background p-4 shadow-lg">
            <p className="flex items-center gap-2 text-sm text-muted-foreground">
              <Clock className="h-4 w-4" />
              Bản xem trước có hiệu lực đến {formatDateTime(preview.expires_at)}
            </p>
            <div className="flex gap-2">
              <Button variant="outline" onClick={reset}>
                Hủy
              </Button>
              <Button onClick={() => setConfirming(true)}>
                <CheckCircle2 /> Xác nhận tạo đề
              </Button>
            </div>
          </div>
          <ConfirmDialog
            open={confirming}
            onOpenChange={setConfirming}
            title="Tạo đề thi từ file này?"
            description={
              <>
                Hệ thống kiểm tra lại file đã tải lên và tạo đề{" "}
                <b>{preview.title}</b> ({preview.total_questions} câu,{" "}
                {preview.image_count} ảnh) ở trạng thái <b>Nháp</b>. Sinh viên
                chưa thấy đề cho đến khi bạn xuất bản.
              </>
            }
            confirmLabel="Tạo đề"
            pending={save.isPending}
            onConfirm={() => save.mutate(preview)}
          />
        </>
      )}

      {success && (
        <Alert className="border-green-600/40 bg-green-50 dark:bg-green-950/30">
          <CheckCircle2 className="text-green-600" />
          <AlertTitle>
            {success.already_imported
              ? `Đề “${success.title}” đã được tạo từ bản xem trước này trước đó`
              : `Đã tạo đề: ${success.title}`}
          </AlertTitle>
          <AlertDescription>
            <p>
              {success.total_questions} câu hỏi (Part {success.parts.join(", ")}
              ). Đề ở trạng thái Nháp.
            </p>
            <div className="mt-3 flex gap-2">
              <Button asChild size="sm">
                <Link to="/exams/$examId" params={{ examId: success.exam_id }}>
                  Xem & chỉnh sửa
                </Link>
              </Button>
              <Button asChild size="sm" variant="outline">
                <Link to="/exams">Danh sách đề</Link>
              </Button>
              <Button size="sm" variant="ghost" onClick={reset}>
                Import file khác
              </Button>
            </div>
          </AlertDescription>
        </Alert>
      )}
    </div>
  )
}
