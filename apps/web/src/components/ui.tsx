import type * as React from "react";
import { cn } from "@/lib/cn";

type ButtonVariant = "solid" | "primary" | "outline" | "ghost" | "dark";
const BUTTON = "inline-flex h-10 items-center justify-center gap-2 whitespace-nowrap rounded-full px-5 text-sm font-medium transition-colors";
const PRIMARY = "bg-accent text-white hover:bg-raspberry-deep";
const VARIANT: Record<ButtonVariant, string> = {
  solid: PRIMARY, // the main action is raspberry (PRD §11, §16)
  primary: PRIMARY,
  outline: "border border-rule-strong bg-surface text-foreground hover:border-accent hover:text-accent",
  ghost: "text-foreground hover:bg-sunk",
  dark: "bg-espresso text-on-dark hover:bg-espresso/90",
};
/** Button styling, also applied to links that look like buttons. */
export const buttonClass = (variant: ButtonVariant = "solid", className?: string) => cn(BUTTON, VARIANT[variant], className);

export function Input({ className, ...props }: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn("h-10 w-full min-w-0 rounded-lg border border-rule-strong bg-surface px-3 text-sm placeholder:text-subtle focus:border-accent", className)}
      {...props}
    />
  );
}

export function NativeSelect({ className, ...props }: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return <select className={cn("h-10 w-full min-w-0 rounded-lg border border-rule-strong bg-surface px-3 text-sm focus:border-accent", className)} {...props} />;
}

export function Badge({ className, tone = "default", ...props }: React.HTMLAttributes<HTMLSpanElement> & { tone?: "default" | "sample" }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium",
        tone === "sample" ? "bg-accent-wash text-foreground" : "border border-rule-strong text-muted",
        className,
      )}
      {...props}
    />
  );
}

export function Skeleton({ className }: { className?: string }) {
  return <div aria-hidden className={cn("animate-pulse rounded-md bg-sunk", className)} />;
}

export function PageHeading({ eyebrow, title, children }: { eyebrow?: React.ReactNode; title: string; children?: React.ReactNode }) {
  return (
    <header className="space-y-3 pt-12">
      {eyebrow && <p className="text-sm text-muted">{eyebrow}</p>}
      <h1 className="font-display text-[clamp(2.5rem,7vw,4.5rem)] font-semibold leading-[0.95] tracking-tight">{title}</h1>
      {children && <div className="max-w-prose text-lg text-muted">{children}</div>}
    </header>
  );
}

/** White card with a rose-beige border (PRD §33); `lift` adds the hover elevation. */
export const cardClass = (lift = false, className?: string) =>
  cn("rounded-2xl border border-rule bg-surface", lift && "card-lift hover:border-accent/60", className);

export function SectionHeader({ id, title, action, children }: { id: string; title: string; action?: React.ReactNode; children?: React.ReactNode }) {
  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h2 id={id} className="font-display text-3xl font-semibold sm:text-4xl">{title}</h2>
        {action}
      </div>
      {children && <p className="max-w-prose text-sm text-muted">{children}</p>}
    </div>
  );
}
