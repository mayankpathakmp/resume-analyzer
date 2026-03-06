"use client";

import { useState } from "react";
import FileUpload from "@/components/FileUpload";
import ResultsDashboard from "@/components/ResultsDashboard";
import { AnalysisResult } from "@/types";
import { ArrowLeft, Brain } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Home() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async (file: File, jobDescription: string) => {
    setIsLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append("file", file);
    if (jobDescription.trim()) {
      formData.append("job_description", jobDescription);
    }

    try {
      const res = await fetch(`${API_URL}/analyze`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Server error (${res.status})`);
      }

      const data: AnalysisResult = await res.json();
      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong. Try again."
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
  };

  return (
    <main className="min-h-screen py-12 px-4">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="text-center mb-10">
          <div className="flex items-center justify-center gap-3 mb-3">
            <Brain className="w-10 h-10 text-blue-600" />
            <h1 className="text-3xl font-bold text-gray-900">
              AI Resume Analyzer
            </h1>
          </div>
          <p className="text-gray-500">
            Upload your resume for instant AI-powered scoring, skill extraction,
            and improvement suggestions.
          </p>
        </div>

        {/* Main Content */}
        {!result ? (
          <>
            <FileUpload onAnalyze={handleAnalyze} isLoading={isLoading} />
            {error && (
              <div className="mt-4 p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
                {error}
              </div>
            )}
          </>
        ) : (
          <>
            <button
              onClick={handleReset}
              className="mb-6 flex items-center gap-2 text-sm text-blue-600 hover:text-blue-800 transition-colors"
            >
              <ArrowLeft className="w-4 h-4" />
              Analyze another resume
            </button>
            <ResultsDashboard result={result} />
          </>
        )}

        {/* Footer */}
        <footer className="mt-16 text-center text-xs text-gray-400">
          Built with Next.js + FastAPI + NLP &middot; AI Resume Analyzer
        </footer>
      </div>
    </main>
  );
}
