import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function currency(value: number) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value);
}

export function percent(value: number) {
  return `${Math.round(value * 100)}%`;
}

export function formatRelativeTime(fromIso: string, toIso: string) {
  const delta = Math.max(
    0,
    Math.round((new Date(toIso).getTime() - new Date(fromIso).getTime()) / 1000),
  );

  if (delta < 5) return "just now";
  if (delta < 60) return `${delta}s ago`;
  const minutes = Math.floor(delta / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  return `${hours}h ago`;
}

export function stripHtmlTags(html: string) {
  return html.replace(/<[^>]*>/g, "");
}

export function getIterationNarrative(index: number) {
  if (index === 0) return "baseline";
  if (index === 1) return "collapse";
  if (index >= 11) return "converged";
  if (index >= 8) return "tightening";
  if (index >= 4) return "recovery";
  return "course-correcting";
}
