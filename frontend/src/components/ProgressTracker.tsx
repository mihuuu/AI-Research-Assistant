import { SessionStatus } from "@/types";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { CircleAlert, Check } from "lucide-react";
import { cn } from "@/lib/utils";

interface ProgressTrackerProps {
  status: SessionStatus;
}

const STEPS: { key: SessionStatus; label: string }[] = [
  { key: "searching", label: "Searching Papers" },
  { key: "analyzing", label: "Analyzing Papers" },
  { key: "synthesizing", label: "Synthesizing Results" },
  { key: "completed", label: "Complete" },
];

function stepIndex(status: SessionStatus): number {
  if (status === "failed") return -1;
  const idx = STEPS.findIndex((s) => s.key === status);
  return idx >= 0 ? idx : -1;
}

export default function ProgressTracker({ status }: ProgressTrackerProps) {
  const current = stepIndex(status);

  if (status === "failed") {
    return (
      <Alert variant="destructive">
        <CircleAlert className="size-4" />
        <AlertDescription>
          Research pipeline failed. Please try again.
        </AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="flex items-center justify-center gap-2">
      {STEPS.map((step, i) => {
        const isActive = i === current;
        const isDone = i < current;

        return (
          <div key={step.key} className="flex items-center gap-2">
            <div className="flex items-center gap-2">
              <div
                className={cn(
                  "flex size-8 items-center justify-center rounded-full text-sm font-medium transition-colors",
                  isDone && "bg-primary text-primary-foreground",
                  isActive && "bg-primary text-primary-foreground ring-3 ring-primary/20",
                  !isDone && !isActive && "bg-muted text-muted-foreground"
                )}
              >
                {isDone ? <Check className="size-4" strokeWidth={3} /> : i + 1}
              </div>
              <span
                className={cn(
                  "text-sm font-medium",
                  isDone && "text-foreground",
                  isActive && "text-foreground",
                  !isDone && !isActive && "text-muted-foreground"
                )}
              >
                {step.label}
                {isActive && status !== "completed" && (
                  <span className="ml-1 inline-block animate-pulse">...</span>
                )}
              </span>
            </div>
            {i < STEPS.length - 1 && (
              <div
                className={cn(
                  "h-px w-8",
                  isDone ? "bg-primary" : "bg-border"
                )}
              />
            )}
          </div>
        );
      })}
    </div>
  );
}
