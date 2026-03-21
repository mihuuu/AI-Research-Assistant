export type SessionStatus =
  | "pending"
  | "searching"
  | "analyzing"
  | "synthesizing"
  | "completed"
  | "failed";

export interface Author {
  name: string;
  author_id: string | null;
}

export interface Paper {
  id: string;
  semantic_scholar_id: string | null;
  title: string;
  authors: Author[];
  year: number | null;
  abstract: string | null;
  url: string | null;
  citation_count: number | null;
}

export interface PaperSummary {
  paper_id: string;
  title: string;
  problem: string;
  methods: string;
  datasets: string;
  results: string;
  limitations: string;
  key_contributions: string;
}

export interface ResearchSession {
  id: string;
  topic: string;
  status: SessionStatus;
  papers: Paper[];
  summaries: PaperSummary[];
  outputs: Record<string, string>;
  created_at: string;
  updated_at: string;
}

export interface ResearchSessionListItem {
  id: string;
  topic: string;
  status: SessionStatus;
  paper_count: number;
  created_at: string;
}

export type OutputTab =
  | "comparison_table"
  | "common_approaches"
  | "research_gaps"
  | "literature_review"
  | "outline";

export const OUTPUT_TAB_LABELS: Record<OutputTab, string> = {
  comparison_table: "Comparison Table",
  common_approaches: "Common Approaches",
  research_gaps: "Research Gaps",
  literature_review: "Literature Review",
  outline: "Outline",
};
