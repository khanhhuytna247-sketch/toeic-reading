import { Link } from "@tanstack/react-router"

import { cn } from "@/lib/utils"

interface LogoProps {
  variant?: "full" | "icon" | "responsive"
  className?: string
  asLink?: boolean
}

/** Brand mark of the Figma design: blue "T" tile + "TOEIC Pro / Cổng giảng viên". */
export function Logo({
  variant = "full",
  className,
  asLink = true,
}: LogoProps) {
  const mark = (
    <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-primary text-lg font-bold text-primary-foreground">
      T
    </span>
  )
  const text = (
    <span
      className={cn(
        "flex flex-col leading-tight",
        variant === "responsive" && "group-data-[collapsible=icon]:hidden",
      )}
    >
      <span className="text-base font-bold">TOEIC Pro</span>
      <span className="text-xs opacity-70">Cổng giảng viên</span>
    </span>
  )

  const content = (
    <span className={cn("flex items-center gap-3", className)}>
      {mark}
      {variant !== "icon" && text}
    </span>
  )

  if (!asLink) {
    return content
  }

  return <Link to="/">{content}</Link>
}
