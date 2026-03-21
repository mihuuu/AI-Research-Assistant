"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, Loader2 } from "lucide-react";
import ProgressTracker from "@/components/ProgressTracker";
import PaperCard from "@/components/PaperCard";
import OutputPanel from "@/components/OutputPanel";
import { Button } from "@/components/ui/button";
import { getResearchSession, subscribeToResearch } from "@/lib/api";
import { ResearchSession, SessionStatus } from "@/types";

export default function ResearchPage() {
  const params = useParams();
  const sessionId = params.id as string;
  const [session, setSession] = useState<ResearchSession | null>(null);
  const [status, setStatus] = useState<SessionStatus>("pending");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;

    async function loadSession() {
      try {
        const data = await getResearchSession(sessionId);
        if (cancelled) return;
        setSession(data);
        setStatus(data.status);
      } catch {
        /* ignore */
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    loadSession();

    const es = subscribeToResearch(
      sessionId,
      (event, data) => {
        if (cancelled) return;
        if (event === "status") {
          setStatus(data.status as SessionStatus);
          if (data.status === "completed") {
            loadSession();
          }
        }
        if (event === "error") {
          setStatus("failed");
        }
      },
      () => {
        if (!cancelled) loadSession();
      },
    );

    return () => {
      cancelled = true;
      es.close();
    };
  }, [sessionId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-32">
        <Loader2 className="size-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <div className="mb-6">
        <Button
          variant="ghost"
          size="sm"
          nativeButton={false}
          render={<Link href="/" />}
        >
          <ArrowLeft />
          Back to Search
        </Button>
      </div>

      {session && (
        <h1 className="mb-2 text-2xl font-bold text-foreground">
          {session.topic}
        </h1>
      )}

      <div className="mb-8">
        <ProgressTracker status={status} />
      </div>

      {session && session.papers.length > 0 && (
        <section className="mb-8">
          <h2 className="mb-4 text-lg font-semibold text-foreground">
            Papers Found ({session.papers.length})
          </h2>
          <div className="flex flex-col gap-3">
            {session.papers.map((paper) => {
              const summary = session.summaries.find(
                (s) => s.paper_id === paper.id,
              );
              return (
                <PaperCard key={paper.id} paper={paper} summary={summary} />
              );
            })}
          </div>
        </section>
      )}

      {session && Object.keys(session.outputs).length > 0 && (
        <section>
          <h2 className="mb-4 text-lg font-semibold text-foreground">
            Synthesis & Analysis
          </h2>
          <OutputPanel outputs={session.outputs} />
        </section>
      )}

      {status !== "completed" && status !== "failed" && (
        <p className="mt-8 text-center text-sm text-muted-foreground">
          Results will appear here as each agent completes its work...
        </p>
      )}
    </div>
  );
}
