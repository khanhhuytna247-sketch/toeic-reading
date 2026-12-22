import { useQuery } from "@tanstack/react-query"
import { createFileRoute, Link } from "@tanstack/react-router"
import { FlaskConical, Percent, Target, Users } from "lucide-react"

import { type ExamAnalytics, ExamsService } from "@/client"
import { PageHeader } from "@/components/Common/PageHeader"
import { QueryError } from "@/components/Exams/QueryError"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

export const Route = createFileRoute("/_layout/exams/$examId/analytics")({
  component: ExamAnalyticsPage,
  head: () => ({ meta: [{ title: "Thống kê đề - TOEIC Reading" }] }),
})

function Stat({
  icon: Icon,
  label,
  value,
  note,
}: {
  icon: typeof Users
  label: string
  value: string
  note?: string
}) {
  return (
    <Card className="gap-3 py-6">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardDescription className="text-sm font-medium">
          {label}
        </CardDescription>
        <span className="flex size-9 items-center justify-center rounded-lg bg-secondary text-primary">
          <Icon className="size-5" />
        </span>
      </CardHeader>
      <CardContent>
        <div className="text-[28px] font-bold leading-9">{value}</div>
        {note && <p className="mt-1 text-xs text-muted-foreground">{note}</p>}
      </CardContent>
    </Card>
  )
}

function AnalyticsContent({ data }: { data: ExamAnalytics }) {
  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        crumbs={[{ label: "Đề thi", to: "/exams" }, { label: "Thống kê" }]}
        title="Thống kê"
        description={
          <>
            <span className="font-medium text-foreground">{data.title}</span> ·
            Số liệu lấy trực tiếp từ các lượt thi đã nộp trong CSDL.
          </>
        }
        actions={
          <Link
            to="/exams/$examId"
            params={{ examId: data.exam_id }}
            className="inline-flex h-10 items-center rounded-lg border bg-card px-4 text-sm font-medium hover:bg-muted"
          >
            Xem đề thi
          </Link>
        }
      />
      {(data.demo_attempt_count ?? 0) > 0 && (
        <Alert className="border-warning/40 bg-warning-bg">
          <FlaskConical className="text-warning" />
          <AlertTitle>Có dữ liệu DEMO</AlertTitle>
          <AlertDescription>
            {data.demo_attempt_count}/{data.attempt_count} lượt thi là dữ liệu
            giả lập do script seed_demo_attempts tạo (tài khoản demo.student*),
            không phải bài làm thật của sinh viên.
          </AlertDescription>
        </Alert>
      )}
      <div className="grid gap-4 sm:grid-cols-3">
        <Stat
          icon={Users}
          label="Tổng lượt thi"
          value={String(data.attempt_count)}
          note={`${data.submitted_count} lượt đã nộp`}
        />
        <Stat
          icon={Target}
          label="Số câu đúng trung bình"
          value={
            data.average_correct == null
              ? "—"
              : `${data.average_correct}/${data.total_questions}`
          }
        />
        <Stat
          icon={Percent}
          label="Tỉ lệ đúng trung bình"
          value={
            data.average_percent == null ? "—" : `${data.average_percent}%`
          }
        />
      </div>
      <Card>
        <CardHeader>
          <CardTitle className="text-xl">
            Top 10 câu hỏi sai nhiều nhất
          </CardTitle>
          <CardDescription>
            Gộp theo số thứ tự câu qua các phiên bản của đề. Tỉ lệ sai = số lượt
            sai / số lượt có trả lời câu đó (câu bỏ trống không tính là sai).
          </CardDescription>
        </CardHeader>
        <CardContent>
          {data.top_wrong.length === 0 ? (
            <p className="py-8 text-center text-muted-foreground">
              {data.submitted_count === 0
                ? "Chưa có lượt thi nào được nộp."
                : "Chưa có câu nào bị làm sai."}
            </p>
          ) : (
            <div className="overflow-hidden rounded-xl border">
              <Table>
                <TableHeader className="bg-muted">
                  <TableRow className="text-xs uppercase">
                    <TableHead className="w-16 pl-4">Hạng</TableHead>
                    <TableHead>Câu hỏi</TableHead>
                    <TableHead className="w-24">Part</TableHead>
                    <TableHead className="w-64">Tỉ lệ sai</TableHead>
                    <TableHead className="w-36 text-right pr-4">
                      Số lượt sai
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {data.top_wrong.map((q, i) => (
                    <TableRow key={q.question_number}>
                      <TableCell className="pl-4">
                        <span
                          className={`flex size-7 items-center justify-center rounded-full text-xs font-semibold ${
                            i < 3
                              ? "bg-error-bg text-destructive"
                              : "bg-muted text-muted-foreground"
                          }`}
                        >
                          {i + 1}
                        </span>
                      </TableCell>
                      <TableCell className="max-w-md">
                        <div className="font-semibold">
                          Câu {q.question_number}
                        </div>
                        <div className="truncate text-xs text-muted-foreground">
                          {q.stem ?? "(Part 6 – chỗ trống)"}
                        </div>
                      </TableCell>
                      <TableCell>
                        <span className="rounded-md bg-secondary px-2 py-0.5 text-xs font-medium text-primary">
                          Part {q.part_number}
                        </span>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-3">
                          <div className="h-2 flex-1 rounded-full bg-muted">
                            <div
                              className="h-2 rounded-full bg-destructive"
                              style={{ width: `${q.wrong_rate}%` }}
                            />
                          </div>
                          <span className="w-12 text-sm font-semibold">
                            {q.wrong_rate}%
                          </span>
                        </div>
                      </TableCell>
                      <TableCell className="pr-4 text-right">
                        {q.wrong_count}
                        <span className="block text-xs text-muted-foreground">
                          /{q.answered_count} lượt trả lời
                        </span>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

function ExamAnalyticsPage() {
  const { examId } = Route.useParams()
  const { data, isPending, isError, error, refetch } = useQuery({
    queryKey: ["exam-analytics", examId],
    queryFn: async () =>
      (await ExamsService.readExamAnalytics({ path: { exam_id: examId } }))
        .data,
  })
  if (isPending) return <Skeleton className="h-96 w-full" />
  if (isError) return <QueryError error={error} onRetry={() => refetch()} />
  return <AnalyticsContent data={data} />
}
