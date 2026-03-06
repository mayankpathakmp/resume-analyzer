"use client";

import { AnalysisResult } from "@/types";
import {
  Target,
  BookOpen,
  Briefcase,
  Lightbulb,
  BarChart3,
  Tag,
  AlertTriangle,
  CheckCircle2,
} from "lucide-react";

interface ResultsDashboardProps {
  result: AnalysisResult;
}

function ScoreRing({ score }: { score: number }) {
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;
  const color =
    score >= 80
      ? "text-green-500"
      : score >= 60
      ? "text-yellow-500"
      : score >= 40
      ? "text-orange-500"
      : "text-red-500";

  return (
    <div className="relative w-36 h-36 mx-auto">
      <svg className="w-full h-full -rotate-90" viewBox="0 0 120 120">
        <circle
          cx="60"
          cy="60"
          r={radius}
          fill="none"
          stroke="#e5e7eb"
          strokeWidth="8"
        />
        <circle
          cx="60"
          cy="60"
          r={radius}
          fill="none"
          className={color}
          stroke="currentColor"
          strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 1s ease-out" }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-3xl font-bold">{score}</span>
        <span className="text-xs text-gray-500">/ 100</span>
      </div>
    </div>
  );
}

function ScoreBar({ label, value }: { label: string; value: number }) {
  const color =
    value >= 80
      ? "bg-green-500"
      : value >= 60
      ? "bg-yellow-500"
      : value >= 40
      ? "bg-orange-500"
      : "bg-red-500";

  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span className="text-gray-600 capitalize">
          {label.replace("_score", "").replace("_", " ")}
        </span>
        <span className="font-semibold">{value}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2.5">
        <div
          className={`${color} h-2.5 rounded-full transition-all duration-700`}
          style={{ width: `${value}%` }}
        />
      </div>
    </div>
  );
}

function SkillTag({ skill }: { skill: string }) {
  return (
    <span className="inline-block bg-blue-100 text-blue-700 text-xs font-medium px-2.5 py-1 rounded-full">
      {skill}
    </span>
  );
}

export default function ResultsDashboard({ result }: ResultsDashboardProps) {
  const hasJobMatch = Object.keys(result.keyword_match).length > 0;

  return (
    <div className="space-y-6">
      {/* Overall Score */}
      <div className="bg-white rounded-xl shadow-sm border p-6 text-center">
        <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center justify-center gap-2">
          <Target className="w-5 h-5" />
          Overall Resume Score
        </h2>
        <ScoreRing score={result.score} />
        <p className="mt-3 text-sm text-gray-500">
          {result.score >= 80
            ? "Excellent! Your resume is strong."
            : result.score >= 60
            ? "Good foundation. A few improvements can push it higher."
            : "Needs work. Follow the suggestions below."}
        </p>
      </div>

      {/* Score Breakdown */}
      <div className="bg-white rounded-xl shadow-sm border p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
          <BarChart3 className="w-5 h-5" />
          Score Breakdown
        </h2>
        <div className="space-y-4">
          {Object.entries(result.summary).map(([key, value]) => (
            <ScoreBar key={key} label={key} value={value} />
          ))}
        </div>
      </div>

      {/* Skills Found */}
      <div className="bg-white rounded-xl shadow-sm border p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
          <Tag className="w-5 h-5" />
          Skills Detected
        </h2>
        {Object.keys(result.skills).length === 0 ? (
          <p className="text-gray-400 text-sm">No skills detected.</p>
        ) : (
          <div className="space-y-3">
            {Object.entries(result.skills).map(([category, skills]) => (
              <div key={category}>
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1.5">
                  {category.replace("_", " ")}
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {skills.map((s) => (
                    <SkillTag key={s} skill={s} />
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Experience & Education */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white rounded-xl shadow-sm border p-6">
          <h2 className="text-lg font-semibold text-gray-800 mb-3 flex items-center gap-2">
            <Briefcase className="w-5 h-5" />
            Experience
          </h2>
          <div className="space-y-2 text-sm text-gray-600">
            <p>
              <span className="font-medium">Years:</span>{" "}
              {result.experience.estimated_years > 0
                ? `~${result.experience.estimated_years} years (${result.experience.year_range})`
                : "Not detected"}
            </p>
            <p>
              <span className="font-medium">Section found:</span>{" "}
              {result.experience.has_section ? "Yes" : "No"}
            </p>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border p-6">
          <h2 className="text-lg font-semibold text-gray-800 mb-3 flex items-center gap-2">
            <BookOpen className="w-5 h-5" />
            Education
          </h2>
          <div className="space-y-2 text-sm text-gray-600">
            <p>
              <span className="font-medium">Degrees:</span>{" "}
              {result.education.degrees.length > 0
                ? result.education.degrees.join(", ")
                : "Not detected"}
            </p>
            <p>
              <span className="font-medium">Section found:</span>{" "}
              {result.education.has_section ? "Yes" : "No"}
            </p>
          </div>
        </div>
      </div>

      {/* Job Match (conditional) */}
      {hasJobMatch && (
        <div className="bg-white rounded-xl shadow-sm border p-6">
          <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <Target className="w-5 h-5" />
            Job Description Match
          </h2>

          <div className="grid grid-cols-2 gap-4 mb-4">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <p className="text-2xl font-bold text-blue-600">
                {result.keyword_match.similarity_pct}%
              </p>
              <p className="text-xs text-gray-500">Content Similarity</p>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <p className="text-2xl font-bold text-green-600">
                {result.keyword_match.match_rate}%
              </p>
              <p className="text-xs text-gray-500">Keyword Match Rate</p>
            </div>
          </div>

          {result.keyword_match.matched_keywords &&
            result.keyword_match.matched_keywords.length > 0 && (
              <div className="mb-3">
                <p className="text-xs font-semibold text-green-600 uppercase tracking-wide mb-1.5 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Matched Keywords
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {result.keyword_match.matched_keywords.map((k) => (
                    <span
                      key={k}
                      className="inline-block bg-green-100 text-green-700 text-xs px-2 py-0.5 rounded-full"
                    >
                      {k}
                    </span>
                  ))}
                </div>
              </div>
            )}

          {result.keyword_match.missing_keywords &&
            result.keyword_match.missing_keywords.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-orange-600 uppercase tracking-wide mb-1.5 flex items-center gap-1">
                  <AlertTriangle className="w-3.5 h-3.5" /> Missing Keywords
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {result.keyword_match.missing_keywords.map((k) => (
                    <span
                      key={k}
                      className="inline-block bg-orange-100 text-orange-700 text-xs px-2 py-0.5 rounded-full"
                    >
                      {k}
                    </span>
                  ))}
                </div>
              </div>
            )}
        </div>
      )}

      {/* Suggestions */}
      <div className="bg-white rounded-xl shadow-sm border p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
          <Lightbulb className="w-5 h-5 text-yellow-500" />
          Suggestions
        </h2>
        <ul className="space-y-3">
          {result.suggestions.map((suggestion, i) => (
            <li key={i} className="flex gap-3 text-sm text-gray-600">
              <span className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center text-xs font-bold">
                {i + 1}
              </span>
              {suggestion}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
