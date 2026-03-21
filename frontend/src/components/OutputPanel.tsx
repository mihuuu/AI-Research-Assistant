"use client";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent } from "@/components/ui/card";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { OutputTab, OUTPUT_TAB_LABELS } from "@/types";

interface OutputPanelProps {
  outputs: Record<string, string>;
}

const TABS: OutputTab[] = [
  "comparison_table",
  "common_approaches",
  "research_gaps",
  "literature_review",
  "outline",
];

export default function OutputPanel({ outputs }: OutputPanelProps) {
  return (
    <Card>
      <Tabs defaultValue="comparison_table">
        <TabsList variant="line" className="w-full justify-start px-4 pt-2">
          {TABS.map((tab) => (
            <TabsTrigger key={tab} value={tab}>
              {OUTPUT_TAB_LABELS[tab]}
            </TabsTrigger>
          ))}
        </TabsList>
        {TABS.map((tab) => (
          <TabsContent key={tab} value={tab}>
            <CardContent className="pt-2">
              {outputs[tab] ? (
                <div className="prose prose-sm max-w-none dark:prose-invert prose-table:w-full prose-th:bg-muted prose-th:p-2 prose-td:p-2 prose-th:text-left prose-table:border-collapse prose-th:border prose-th:border-border prose-td:border prose-td:border-border">
                  <Markdown remarkPlugins={[remarkGfm]}>
                    {outputs[tab]}
                  </Markdown>
                </div>
              ) : (
                <p className="py-8 text-center text-muted-foreground">
                  No content generated yet for this tab.
                </p>
              )}
            </CardContent>
          </TabsContent>
        ))}
      </Tabs>
    </Card>
  );
}
