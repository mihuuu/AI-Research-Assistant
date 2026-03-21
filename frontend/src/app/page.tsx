"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import SearchBar from "@/components/SearchBar";
import { startResearch, listResearchSessions } from "@/lib/api";
import { ResearchSessionListItem, SessionStatus } from "@/types";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

const STATUS_VARIANT: Record<
  SessionStatus,
  "default" | "secondary" | "destructive" | "outline"
> = {
  pending: "outline",
  searching: "default",
  analyzing: "secondary",
  synthesizing: "secondary",
  completed: "default",
  failed: "destructive",
};

export default function HomePage() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [sessions, setSessions] = useState<ResearchSessionListItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listResearchSessions()
      .then(setSessions)
      .catch(() => {});
  }, []);

  const handleSearch = async (topic: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const { session_id } = await startResearch(topic);
      router.push(`/research/${session_id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to start research");
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center px-6 py-20">
      <div className="mb-12 text-center">
        <h1 className="mb-3 text-4xl font-bold tracking-tight text-foreground">
          AI Research Assistant
        </h1>
        <p className="max-w-lg text-lg text-muted-foreground">
          Search academic papers, extract structured summaries, and generate
          comparison tables, literature reviews, and research outlines.
        </p>
      </div>

      <SearchBar onSearch={handleSearch} isLoading={isLoading} />

      {error && <p className="mt-4 text-sm text-destructive">{error}</p>}

      {sessions.length > 0 && (
        <div className="mt-16 w-full max-w-2xl">
          <h2 className="mb-4 text-lg font-semibold text-foreground">
            Recent Research
          </h2>
          <div className="flex flex-col gap-3">
            {sessions.map((session) => (
              <Link key={session.id} href={`/research/${session.id}`}>
                <Card className="transition-colors hover:bg-muted/50">
                  <CardContent className="flex items-center justify-between">
                    <div>
                      <p className="font-medium text-card-foreground">
                        {session.topic}
                      </p>
                      <p className="mt-0.5 text-sm text-muted-foreground">
                        {session.paper_count} papers &middot;{" "}
                        {new Date(session.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <Badge variant={STATUS_VARIANT[session.status]}>
                      {session.status}
                    </Badge>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
