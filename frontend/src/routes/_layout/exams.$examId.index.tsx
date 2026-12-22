import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { createFileRoute, Link } from "@tanstack/react-router"
import {
  BarChart3,
  Check,
  History,
  Lock,
  Pencil,
  Settings2,
  X,
} from "lucide-react"
import { useState } from "react"

import {
  type ExamDetail,
  ExamsService,
  type PassageAdmin,
  type QuestionAdmin,
} from "@/client"
import { AuthImage } from "@/components/Exams/AuthImage"
import {
  formatDateTime,
  fromLocalInput,
  statusLabel,
  toLocalInput,
} from "@/components/Exams/datetime"
import { QueryError } from "@/components/Exams/QueryError"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { LoadingButton } from "@/components/ui/loading-button"
import { Skeleton } from "@/components/ui/skeleton"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

export const Route = createFileRoute("/_layout/exams/$examId/")({
  component: EditExam,
  head: () => ({ meta: [{ title: "Chỉnh sửa đề - TOEIC Reading" }] }),
})

const examQuery = (examId: string) => ({
  queryKey: ["exam", examId],
  queryFn: async () =>
    (await ExamsService.readExam({ path: { exam_id: examId } })).data,
})

const textareaClass =
  "w-full rounded-md border bg-transparent px-3 py-2 text-sm shadow-xs outline-none focus-visible:ring-2 focus-visible:ring-ring"

/** After a content save: refresh, and say when a new version was created. */
function useContentSaved(examId: string) {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  return {
    onSuccess: (res: { data: { message: string } }) =>
      showSuccessToast(res.data.message),
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["exam", examId] })
      queryClient.invalidateQueries({ queryKey: ["exams"] })
    },
  }
}

function SettingsForm({ exam }: { exam: ExamDetail }) {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const [editing, setEditing] = useState(false)
  const [title, setTitle] = useState(exam.title)
  const [description, setDescription] = useState(exam.description ?? "")
  const [duration, setDuration] = useState(String(exam.duration_minutes))
  const [openAt, setOpenAt] = useState(toLocalInput(exam.open_at))
  const [closeAt, setCloseAt] = useState(toLocalInput(exam.close_at))

  const minutes = Number(duration)
  const errors = [
    !title.trim() && "Tên đề không được để trống",
    !(Number.isInteger(minutes) && minutes >= 1 && minutes <= 300) &&
      "Thời gian làm bài từ 1 đến 300 phút",
    openAt &&
      closeAt &&
      new Date(closeAt) <= new Date(openAt) &&
      "Thời gian đóng phải sau thời gian mở",
  ].filter(Boolean) as string[]

  const save = useMutation({
    mutationFn: () =>
      ExamsService.updateExam({
        path: { exam_id: exam.id },
        body: {
          title: title.trim(),
          description: description.trim() || null,
          duration_minutes: minutes,
          open_at: fromLocalInput(openAt),
          close_at: fromLocalInput(closeAt),
        },
      }),
    onSuccess: () => {
      showSuccessToast("Đã lưu thông tin đề")
      setEditing(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["exam", exam.id] })
      queryClient.invalidateQueries({ queryKey: ["exams"] })
    },
  })

  if (!editing) {
    return (
      <Card>
        <CardHeader className="flex flex-row items-start justify-between">
          <div>
            <CardTitle className="text-base">Thông tin đề</CardTitle>
            <CardDescription>
              {exam.description || "Chưa có mô tả"}
            </CardDescription>
          </div>
          <Button size="sm" variant="outline" onClick={() => setEditing(true)}>
            <Settings2 /> Sửa thông tin
          </Button>
        </CardHeader>
        <CardContent className="grid gap-1 text-sm sm:grid-cols-3">
          <p>
            <span className="text-muted-foreground">Thời gian làm bài: </span>
            {exam.duration_minutes} phút
          </p>
          <p>
            <span className="text-muted-foreground">Mở: </span>
            {formatDateTime(exam.open_at)}
          </p>
          <p>
            <span className="text-muted-foreground">Đóng: </span>
            {formatDateTime(exam.close_at)}
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className="border-2 border-primary">
      <CardHeader>
        <CardTitle className="text-base">Sửa thông tin đề</CardTitle>
        <CardDescription>
          Không tạo phiên bản mới. Thời gian làm bài mới áp dụng cho lượt bắt
          đầu sau khi lưu; nếu đặt giờ đóng sớm hơn, lượt đang làm sẽ kết thúc
          tại giờ đóng.
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-3">
        <div className="grid gap-1">
          <Label htmlFor="title">Tên đề</Label>
          <Input
            id="title"
            value={title}
            maxLength={255}
            onChange={(e) => setTitle(e.target.value)}
          />
        </div>
        <div className="grid gap-1">
          <Label htmlFor="description">Mô tả</Label>
          <textarea
            id="description"
            className={textareaClass}
            rows={2}
            maxLength={4000}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>
        <div className="grid gap-3 sm:grid-cols-3">
          <div className="grid gap-1">
            <Label htmlFor="duration">Thời gian (phút)</Label>
            <Input
              id="duration"
              type="number"
              min={1}
              max={300}
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
            />
          </div>
          <div className="grid gap-1">
            <Label htmlFor="open">Mở lúc</Label>
            <Input
              id="open"
              type="datetime-local"
              value={openAt}
              onChange={(e) => setOpenAt(e.target.value)}
            />
          </div>
          <div className="grid gap-1">
            <Label htmlFor="close">Đóng lúc</Label>
            <Input
              id="close"
              type="datetime-local"
              value={closeAt}
              onChange={(e) => setCloseAt(e.target.value)}
            />
          </div>
        </div>
        {errors.map((e) => (
          <p key={e} className="text-sm text-destructive">
            {e}
          </p>
        ))}
        <div className="flex gap-2">
          <LoadingButton
            size="sm"
            loading={save.isPending}
            disabled={errors.length > 0}
            onClick={() => save.mutate()}
          >
            <Check /> Lưu
          </LoadingButton>
          <Button size="sm" variant="outline" onClick={() => setEditing(false)}>
            <X /> Hủy
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}

function PassageEditor({
  examId,
  passage,
  partNumber,
}: {
  examId: string
  passage: PassageAdmin
  partNumber: number
}) {
  const [editing, setEditing] = useState(false)
  const [title, setTitle] = useState(passage.title ?? "")
  const [content, setContent] = useState(passage.content ?? "")
  const handlers = useContentSaved(examId)
  const hasImage = !!passage.image_url || !!passage.image_path
  const error =
    !content.trim() && !hasImage
      ? "Bài đọc phải có nội dung hoặc hình ảnh"
      : null

  const save = useMutation({
    mutationFn: () =>
      ExamsService.updatePassage({
        path: { exam_id: examId, passage_id: passage.id },
        body: { title, content },
      }),
    ...handlers,
    onSuccess: (res) => {
      handlers.onSuccess(res)
      setEditing(false)
    },
  })

  return (
    <div className="mt-2 space-y-2 rounded-md bg-muted/60 p-4">
      {editing ? (
        <div className="space-y-2">
          <Input
            value={title}
            maxLength={255}
            placeholder="Tiêu đề bài đọc"
            onChange={(e) => setTitle(e.target.value)}
          />
          <textarea
            className={textareaClass}
            rows={8}
            value={content}
            onChange={(e) => setContent(e.target.value)}
          />
          {partNumber === 6 && (
            <p className="text-xs text-muted-foreground">
              Giữ đúng các chỗ trống {"{{số câu}}"} của nhóm câu hỏi.
            </p>
          )}
          {error && <p className="text-sm text-destructive">{error}</p>}
          <div className="flex gap-2">
            <LoadingButton
              size="sm"
              loading={save.isPending}
              disabled={!!error}
              onClick={() => save.mutate()}
            >
              <Check /> Lưu bài đọc
            </LoadingButton>
            <Button
              size="sm"
              variant="outline"
              onClick={() => setEditing(false)}
            >
              <X /> Hủy
            </Button>
          </div>
        </div>
      ) : (
        <>
          <div className="flex items-start justify-between gap-2">
            <p className="text-xs font-semibold uppercase text-muted-foreground">
              {passage.title}
            </p>
            <Button size="sm" variant="ghost" onClick={() => setEditing(true)}>
              <Pencil /> Sửa bài đọc
            </Button>
          </div>
          {passage.content && (
            <p className="whitespace-pre-line text-sm leading-relaxed">
              {passage.content}
            </p>
          )}
        </>
      )}
      {passage.image_url && (
        <AuthImage url={passage.image_url} alt={passage.title ?? "Hình"} />
      )}
      {!passage.image_url && passage.image_path && (
        <p className="text-sm italic text-muted-foreground">
          [Hình ảnh cũ: {passage.image_path}]
        </p>
      )}
    </div>
  )
}

function QuestionEditor({
  examId,
  question,
  partNumber,
}: {
  examId: string
  question: QuestionAdmin
  partNumber: number
}) {
  const [editing, setEditing] = useState(false)
  const [stem, setStem] = useState(question.stem ?? "")
  const [hint, setHint] = useState(question.hint ?? "")
  const [options, setOptions] = useState(
    Object.fromEntries(question.options.map((o) => [o.label, o.content])),
  )
  const [correct, setCorrect] = useState(
    question.options.find((o) => o.is_correct)?.label ?? "A",
  )
  const handlers = useContentSaved(examId)
  const errors = [
    partNumber !== 6 && !stem.trim() && "Câu hỏi phải có nội dung",
    Object.values(options).some((c) => !c.trim()) &&
      "Đáp án A–D không được để trống",
  ].filter(Boolean) as string[]

  const save = useMutation({
    mutationFn: () =>
      ExamsService.updateQuestion({
        path: { exam_id: examId, question_id: question.id },
        body: {
          stem,
          hint,
          correct_label: correct,
          options: Object.entries(options).map(([label, content]) => ({
            label,
            content,
          })),
        },
      }),
    ...handlers,
    onSuccess: (res) => {
      handlers.onSuccess(res)
      setEditing(false)
    },
  })

  if (!editing) {
    return (
      <div className="rounded-md border p-4">
        <div className="flex items-start justify-between gap-4">
          <p className="font-medium">
            <span className="mr-2 text-primary">
              {question.question_number}.
            </span>
            {question.stem ?? (
              <span className="italic text-muted-foreground">
                (Chỗ trống trong đoạn văn)
              </span>
            )}
          </p>
          <Button size="sm" variant="ghost" onClick={() => setEditing(true)}>
            <Pencil /> Sửa
          </Button>
        </div>
        <ul className="mt-2 grid gap-1 sm:grid-cols-2">
          {question.options.map((o) => (
            <li
              key={o.id}
              className={`rounded px-2 py-1 text-sm ${o.is_correct ? "bg-green-100 font-semibold text-green-800 dark:bg-green-950 dark:text-green-300" : ""}`}
            >
              ({o.label}) {o.content}{" "}
              {o.is_correct && <Check className="inline h-4 w-4" />}
            </li>
          ))}
        </ul>
        {question.hint && (
          <p className="mt-2 text-sm italic text-muted-foreground">
            Gợi ý: {question.hint}
          </p>
        )}
      </div>
    )
  }

  return (
    <div className="space-y-3 rounded-md border-2 border-primary p-4">
      <p className="font-semibold">Sửa câu {question.question_number}</p>
      <label className="block text-sm">
        Nội dung câu hỏi{partNumber === 6 && " (Part 6 có thể để trống)"}
        <textarea
          className={textareaClass}
          rows={2}
          value={stem}
          onChange={(e) => setStem(e.target.value)}
        />
      </label>
      {(["A", "B", "C", "D"] as const).map((label) => (
        <div key={label} className="flex items-center gap-2">
          <input
            type="radio"
            name={`correct-${question.id}`}
            checked={correct === label}
            onChange={() => setCorrect(label)}
            aria-label={`Đáp án đúng ${label}`}
            className="h-4 w-4 accent-green-600"
          />
          <span className="w-6 font-medium">{label}</span>
          <Input
            value={options[label] ?? ""}
            onChange={(e) =>
              setOptions({ ...options, [label]: e.target.value })
            }
          />
        </div>
      ))}
      <p className="text-xs text-muted-foreground">
        Chọn nút tròn để đặt đáp án đúng.
      </p>
      <label className="block text-sm">
        Gợi ý / giải thích (hiển thị cho sinh viên sau khi nộp bài)
        <textarea
          className={textareaClass}
          rows={2}
          value={hint}
          onChange={(e) => setHint(e.target.value)}
        />
      </label>
      {errors.map((e) => (
        <p key={e} className="text-sm text-destructive">
          {e}
        </p>
      ))}
      <div className="flex gap-2">
        <LoadingButton
          size="sm"
          loading={save.isPending}
          disabled={errors.length > 0}
          onClick={() => save.mutate()}
        >
          <Check /> Lưu
        </LoadingButton>
        <Button size="sm" variant="outline" onClick={() => setEditing(false)}>
          <X /> Hủy
        </Button>
      </div>
    </div>
  )
}

function ExamContent({ exam }: { exam: ExamDetail }) {
  const examId = exam.id
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <nav className="mb-1 flex items-center gap-1.5 text-xs text-muted-foreground">
            <Link to="/exams" className="hover:text-foreground">
              Đề thi
            </Link>
            <span>/</span>
            <span>Chỉnh sửa đề</span>
          </nav>
          <h1 className="text-[28px] font-bold leading-9 tracking-tight">
            {exam.title}
          </h1>
          <div className="mt-2 flex flex-wrap gap-2 text-sm">
            <Badge>{statusLabel[exam.status] ?? exam.status}</Badge>
            <Badge variant="outline">
              <History /> Phiên bản {exam.version_no}/{exam.version_count}
            </Badge>
            <Badge variant="outline">{exam.total_questions} câu</Badge>
            {exam.source_filename && (
              <Badge variant="outline">{exam.source_filename}</Badge>
            )}
          </div>
        </div>
        <Button asChild variant="outline">
          <Link to="/exams/$examId/analytics" params={{ examId }}>
            <BarChart3 /> Thống kê
          </Link>
        </Button>
      </div>

      <SettingsForm
        // reset the form when the saved values change
        key={[
          exam.title,
          exam.description,
          exam.duration_minutes,
          exam.open_at,
          exam.close_at,
        ].join("|")}
        exam={exam}
      />

      {exam.version_locked ? (
        <div className="flex items-start gap-2 rounded-md border border-amber-500/50 bg-amber-50 p-3 text-sm dark:bg-amber-950/30">
          <Lock className="mt-0.5 h-4 w-4 text-amber-600" />
          Phiên bản {exam.version_no} đã có sinh viên bắt đầu làm bài. Khi lưu
          chỉnh sửa nội dung, hệ thống tạo phiên bản mới; bài làm, đáp án và kết
          quả của các lượt thi cũ (kể cả lượt đang làm) được giữ nguyên.
        </div>
      ) : (
        <p className="text-sm text-muted-foreground">
          Chưa sinh viên nào làm phiên bản này: chỉnh sửa được lưu trực tiếp.
        </p>
      )}

      <Tabs defaultValue={String(exam.parts[0]?.part_number ?? 5)}>
        <TabsList>
          {exam.parts.map((p) => (
            <TabsTrigger key={p.id} value={String(p.part_number)}>
              Part {p.part_number}
            </TabsTrigger>
          ))}
        </TabsList>
        {exam.parts.map((p) => (
          <TabsContent
            key={p.id}
            value={String(p.part_number)}
            className="space-y-4"
          >
            {p.directions && (
              <p className="text-sm italic text-muted-foreground">
                {p.directions}
              </p>
            )}
            {p.groups.map((g) => (
              <Card key={g.id}>
                {(g.instruction || g.passages.length > 0) && (
                  <CardHeader>
                    {g.instruction && (
                      <CardTitle className="text-base">
                        {g.instruction}
                      </CardTitle>
                    )}
                    {g.passages.map((ps) => (
                      <PassageEditor
                        key={ps.id}
                        examId={examId}
                        passage={ps}
                        partNumber={p.part_number}
                      />
                    ))}
                  </CardHeader>
                )}
                <CardContent
                  className={
                    g.instruction || g.passages.length
                      ? "space-y-3"
                      : "space-y-3 pt-6"
                  }
                >
                  {g.questions.map((q) => (
                    <QuestionEditor
                      key={q.id}
                      examId={examId}
                      question={q}
                      partNumber={p.part_number}
                    />
                  ))}
                </CardContent>
              </Card>
            ))}
          </TabsContent>
        ))}
      </Tabs>
    </div>
  )
}

function EditExam() {
  const { examId } = Route.useParams()
  const { data, isPending, isError, error, refetch } = useQuery(
    examQuery(examId),
  )
  if (isPending) return <Skeleton className="h-96 w-full" />
  if (isError) return <QueryError error={error} onRetry={() => refetch()} />
  return <ExamContent exam={data} />
}
