import Link from "next/link";
import { cn } from "@/lib/cn";
import { toneStyle } from "@/lib/scent";

/** A scent colour shown as a dot. Always next to the name: colour is never the only cue (PRD §8, §37). */
export function ToneDot({ tone, className }: { tone?: string | null; className?: string }) {
  return <span aria-hidden className={cn("tone-dot inline-block size-2.5 shrink-0 rounded-full", className)} style={toneStyle(tone)} />;
}

/** Colourful accord/family chip (PRD §14). A link when `href` is given. */
export function AccordChip({ name, tone, href, size = "md", className }: {
  name: string; tone?: string | null; href?: string; size?: "sm" | "md"; className?: string;
}) {
  const cls = cn(
    "tone-chip inline-flex items-center gap-2 rounded-full border font-medium text-foreground",
    size === "sm" ? "px-2.5 py-0.5 text-xs" : "px-4 py-2 text-sm",
    href && "card-lift",
    className,
  );
  const body = (<><ToneDot tone={tone ?? name} className={size === "sm" ? "size-2" : undefined} />{name}</>);
  return href ? (
    <Link href={href} className={cls} style={toneStyle(tone ?? name)}>{body}</Link>
  ) : (
    <span className={cls} style={toneStyle(tone ?? name)}>{body}</span>
  );
}
