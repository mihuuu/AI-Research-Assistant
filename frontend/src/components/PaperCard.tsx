"use client";

import { Paper, PaperSummary } from "@/types";
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogTrigger,
} from "@/components/ui/dialog";
import { ExternalLink } from "lucide-react";

interface PaperCardProps {
  paper: Paper;
  summary?: PaperSummary;
}

export default function PaperCard({ paper, summary }: PaperCardProps) {
  const authors =
    paper.authors?.map((a) => a.name).join(", ") || "Unknown authors";

  return (
    <Dialog>
      <DialogTrigger
        nativeButton={false}
        render={
          <Card className="cursor-pointer transition-shadow hover:shadow-md" />
        }
      >
        <CardContent className="flex items-start justify-between gap-4">
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2">
              <h3 className="text-base font-medium leading-snug">
                {paper.title}
              </h3>
              {paper.year && <Badge variant="outline">{paper.year}</Badge>}
            </div>
            <p className="mt-1 text-sm text-muted-foreground">{authors}</p>
          </div>
          <div className="flex shrink-0 items-center gap-2">
            {paper.citation_count !== null && (
              <Badge variant="secondary">
                {paper.citation_count} citations
              </Badge>
            )}
          </div>
        </CardContent>
      </DialogTrigger>

      <DialogContent className="sm:max-w-2xl max-h-[85vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-lg leading-snug">
            {paper.title}
          </DialogTitle>
          <DialogDescription>
            {authors} {paper.year && `(${paper.year})`}
          </DialogDescription>
        </DialogHeader>

        <div className="flex items-center gap-2">
          {paper.citation_count !== null && (
            <Badge variant="secondary">{paper.citation_count} citations</Badge>
          )}
          {paper.url && (
            <a
              href={paper.url}
              target="_blank"
              rel="noopener noreferrer"
              onClick={(e) => e.stopPropagation()}
            >
              <Badge variant="outline" className="gap-1">
                <ExternalLink className="size-3" />
                View Paper
              </Badge>
            </a>
          )}
        </div>

        {paper.abstract && (
          <>
            <Separator />
            <div>
              <h4 className="mb-1.5 text-sm font-semibold text-foreground">
                Abstract
              </h4>
              <p className="text-sm leading-relaxed text-muted-foreground">
                {paper.abstract}
              </p>
            </div>
          </>
        )}

        {summary && (
          <>
            <Separator />
            <div className="space-y-3">
              <h4 className="text-sm font-semibold text-foreground">
                AI Summary
              </h4>
              <div className="space-y-2 rounded-lg bg-muted p-4 text-sm">
                <SummaryField label="Problem" value={summary.problem} />
                <SummaryField label="Methods" value={summary.methods} />
                <SummaryField label="Datasets" value={summary.datasets} />
                <SummaryField label="Results" value={summary.results} />
                <SummaryField label="Limitations" value={summary.limitations} />
                <SummaryField
                  label="Key Contributions"
                  value={summary.key_contributions}
                />
              </div>
            </div>
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}

function SummaryField({ label, value }: { label: string; value: string }) {
  if (!value) return null;
  return (
    <div>
      <span className="font-semibold text-foreground">{label}: </span>
      <span className="text-muted-foreground">{value}</span>
    </div>
  );
}
