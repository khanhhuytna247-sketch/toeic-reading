import { createFileRoute } from "@tanstack/react-router"

import useAuth from "@/hooks/useAuth"

export const Route = createFileRoute("/_layout/")({
  component: Dashboard,
  head: () => ({
    meta: [
      {
        title: "Dashboard - FastAPI Template",
      },
    ],
  }),
})

function Dashboard() {
  const { user: currentUser } = useAuth()

  return (
    <div>
      <div>
        <h1 className="text-[28px] font-bold leading-9 tracking-tight truncate">
          Xin chào, {currentUser?.full_name || currentUser?.email}
        </h1>
        <p className="text-muted-foreground">
          Chào mừng bạn quay lại cổng giảng viên TOEIC Pro.
        </p>
      </div>
    </div>
  )
}
