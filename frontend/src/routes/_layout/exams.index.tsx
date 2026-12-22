import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { createFileRoute, Link } from "@tanstack/react-router"
import { BarChart3, FileUp, Lock, Pencil, Rocket, Trash2 } from "lucide-react"
import { useState } from "react"

import { type ExamSummaryPublic, ExamsService } from "@/client"
import { PageHeader } from "@/components/Common/PageHeader"
import { ConfirmDialog } from "@/components/Exams/ConfirmDialog"
import {
  formatDateTime,
  fromLocalInput,
  statusLabel,
  toLocalInput,
} from "@/components/Exams/datetime"
import { QueryError } from "@/components/Exams/QueryError"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Skeleton } from "@/components/ui/skeleton"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

export const examsQueryOptions = {
  queryFn: async () =>
    (await ExamsService.readExams({ query: { limit: 100 } })).data,
  queryKey: ["exams"],
}

export const Route = createFileRoute("/_layout/exams/")({
  component: Exams,
  head: () => ({ meta: [{ title: "Đề thi - TOEIC Reading" }] }),
})

function PublishDialog({
  exam,
  open,
  onOpenChange,
}: {
  exam: ExamSummaryPublic
  open: boolean
  onOpenChange: (open: boolean) => void
}) {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const [openAt, setOpenAt] = useState(
    toLocalInput(exam.open_at ?? new Date().toISOString()),
  )
  const [closeAt, setCloseAt] = useState(toLocalInput(exam.close_at))
  const invalid =
    openAt && closeAt && new Date(closeAt) <= new Date(openAt)
      ? "Thời gian đóng phải sau thời gian mở"
      : closeAt && new Date(closeAt) <= new Date()
        ? "Thời gian đóng đã qua: sinh viên sẽ không làm được đề"
        : null

  const publish = useMutation({
    mutationFn: () =>
      ExamsService.publishExam({
        path: { exam_id: exam.id },
        body: {
          open_at: fromLocalInput(openAt),
          close_at: fromLocalInput(closeAt),
        },
      }),
    onSuccess: () => {
      showSuccessToast(`Đã xuất bản “${exam.title}”`)
      onOpenChange(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["exams"] }),
  })

  return (
    <ConfirmDialog
      open={open}
      onOpenChange={onOpenChange}
      title="Xuất bản đề thi"
      description={
        <>
          Sinh viên sẽ thấy và làm được đề <b>{exam.title}</b> trong khoảng thời
          gian dưới đây. Bỏ trống thời gian đóng nếu không giới hạn.
        </>
      }
      confirmLabel="Xuất bản"
      pending={publish.isPending}
      onConfirm={() => {
        if (!invalid) publish.mutate()
      }}
    >
      <div className="grid gap-3">
        <div className="grid gap-1">
          <Label htmlFor="open_at">Mở lúc</Label>
          <Input
            id="open_at"
            type="datetime-local"
            value={openAt}
            onChange={(e) => setOpenAt(e.target.value)}
          />
        </div>
        <div className="grid gap-1">
          <Label htmlFor="close_at">Đóng lúc (không bắt buộc)</Label>
          <Input
            id="close_at"
            type="datetime-local"
            value={closeAt}
            onChange={(e) => setCloseAt(e.target.value)}
          />
        </div>
        {invalid && <p className="text-sm text-destructive">{invalid}</p>}
      </div>
    </ConfirmDialog>
  )
}

function ExamActions({ exam }: { exam: ExamSummaryPublic }) {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const [dialog, setDialog] = useState<"publish" | "close" | "delete" | null>(
    null,
  )
  const done = (message: string) => () => {
    showSuccessToast(message)
    setDialog(null)
  }
  const close = useMutation({
    mutationFn: () => ExamsService.closeExam({ path: { exam_id: exam.id } }),
    onSuccess: done("Đã đóng đề thi"),
    onError: handleError.bind(showErrorToast),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["exams"] }),
  })
  const remove = useMutation({
    mutationFn: () => ExamsService.deleteExam({ path: { exam_id: exam.id } }),
    onSuccess: done("Đã xóa đề thi"),
    onError: handleError.bind(showErrorToast),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["exams"] }),
  })

  return (
    <div className="grid w-60 grid-cols-2 gap-1.5 [&>*]:w-full">
      <Button asChild size="sm" variant="outline">
        <Link to="/exams/$examId" params={{ examId: exam.id }}>
          <Pencil /> Xem / Sửa
        </Link>
      </Button>
      <Button asChild size="sm" variant="outline">
        <Link to="/exams/$examId/analytics" params={{ examId: exam.id }}>
          <BarChart3 /> Thống kê
        </Link>
      </Button>
      {exam.status === "PUBLISHED" ? (
        <Button
          size="sm"
          variant="secondary"
          onClick={() => setDialog("close")}
        >
          <Lock /> Đóng đề
        </Button>
      ) : (
        <Button size="sm" onClick={() => setDialog("publish")}>
          <Rocket /> {exam.status === "CLOSED" ? "Mở lại" : "Xuất bản"}
        </Button>
      )}
      {exam.attempt_count === 0 && (
        <Button
          size="sm"
          variant="ghost"
          aria-label="Xóa đề"
          onClick={() => setDialog("delete")}
        >
          <Trash2 className="text-destructive" />
        </Button>
      )}

      {dialog === "publish" && (
        <PublishDialog
          exam={exam}
          open
          onOpenChange={(o) => !o && setDialog(null)}
        />
      )}
      <ConfirmDialog
        open={dialog === "close"}
        onOpenChange={(o) => !o && setDialog(null)}
        title="Đóng đề thi?"
        description={
          <>
            Sinh viên không thể bắt đầu đề <b>{exam.title}</b> nữa. Các lượt
            đang làm dở sẽ được <b>nộp tự động</b> tại thời điểm đóng.
          </>
        }
        confirmLabel="Đóng đề"
        destructive
        pending={close.isPending}
        onConfirm={() => close.mutate()}
      />
      <ConfirmDialog
        open={dialog === "delete"}
        onOpenChange={(o) => !o && setDialog(null)}
        title="Xóa đề thi?"
        description={
          <>
            Đề <b>{exam.title}</b> chưa có lượt thi nào. Toàn bộ nội dung, các
            phiên bản và hình ảnh của đề sẽ bị xóa vĩnh viễn.
          </>
        }
        confirmLabel="Xóa"
        destructive
        pending={remove.isPending}
        onConfirm={() => remove.mutate()}
      />
    </div>
  )
}

function ExamsTable() {
  const { data, isPending, isError, error, refetch } =
    useQuery(examsQueryOptions)
  if (isPending) return <Skeleton className="h-40 w-full" />
  if (isError) return <QueryError error={error} onRetry={() => refetch()} />
  if (data.data.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center rounded-lg border border-dashed py-16 text-center">
        <FileUp className="mb-3 h-10 w-10 text-muted-foreground" />
        <h3 className="text-lg font-semibold">Chưa có đề thi</h3>
        <p className="mb-4 text-muted-foreground">
          Import file Word (.docx) có gắn Tags để tạo đề.
        </p>
        <Button asChild>
          <Link to="/exams/import">Import đề thi</Link>
        </Button>
      </div>
    )
  }
  return (
    <div className="rounded-lg border">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Tên đề</TableHead>
            <TableHead>Trạng thái</TableHead>
            <TableHead className="text-right">Số câu</TableHead>
            <TableHead className="text-right">Thời gian</TableHead>
            <TableHead>Phiên bản</TableHead>
            <TableHead className="text-right">Lượt thi</TableHead>
            <TableHead>Mở / Đóng</TableHead>
            <TableHead />
          </TableRow>
        </TableHeader>
        <TableBody>
          {data.data.map((exam) => (
            <TableRow key={exam.id}>
              <TableCell className="min-w-48 whitespace-normal font-medium">
                {exam.title}
              </TableCell>
              <TableCell>
                <Badge
                  variant={
                    exam.status === "PUBLISHED" ? "default" : "secondary"
                  }
                >
                  {statusLabel[exam.status] ?? exam.status}
                </Badge>
              </TableCell>
              <TableCell className="text-right">
                {exam.total_questions}
              </TableCell>
              <TableCell className="text-right">
                {exam.duration_minutes} phút
              </TableCell>
              <TableCell>
                v{exam.version_no} ({exam.version_count})
              </TableCell>
              <TableCell className="text-right">{exam.attempt_count}</TableCell>
              <TableCell className="text-xs text-muted-foreground">
                {formatDateTime(exam.open_at)}
                <br />
                {formatDateTime(exam.close_at)}
              </TableCell>
              <TableCell>
                <ExamActions exam={exam} />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}

function Exams() {
  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        crumbs={[{ label: "Đề thi" }]}
        title="Đề thi TOEIC Reading"
        description="Quản lý, xuất bản và thống kê đề thi (Part 5–7, câu 101–200)."
        actions={
          <Button asChild>
            <Link to="/exams/import">
              <FileUp /> Import đề thi
            </Link>
          </Button>
        }
      />
      <ExamsTable />
    </div>
  )
}
