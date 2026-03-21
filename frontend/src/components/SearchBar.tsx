"use client";

import { useState } from "react";
import { Search, Loader2 } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

interface SearchBarProps {
  onSearch: (topic: string) => void;
  isLoading: boolean;
}

export default function SearchBar({ onSearch, isLoading }: SearchBarProps) {
  const [topic, setTopic] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (topic.trim().length >= 3) {
      onSearch(topic.trim());
    }
  };

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-2xl">
      <div className="flex gap-3">
        <Input
          type="text"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="Enter a research topic (e.g., transformer architectures for NLP)"
          className="h-11 flex-1 text-base"
          disabled={isLoading}
          minLength={3}
        />
        <Button
          type="submit"
          disabled={isLoading || topic.trim().length < 3}
          size="lg"
          className="h-11 px-6"
        >
          {isLoading ? (
            <>
              <Loader2 className="animate-spin" />
              Researching...
            </>
          ) : (
            <>
              <Search />
              Research
            </>
          )}
        </Button>
      </div>
    </form>
  );
}
