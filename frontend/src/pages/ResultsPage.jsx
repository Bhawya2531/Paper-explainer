import { useCallback, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  analyzeFeature,
  getAllAnalyses,
  getErrorMessage,
  getPaper,
} from "../api";
import ErrorBanner from "../components/ErrorBanner";
import FlashcardsView from "../components/FlashcardsView";
import PresentationView from "../components/PresentationView";
import QuizView from "../components/QuizView";
import Spinner from "../components/Spinner";
import TextOrListView from "../components/TextOrListView";

const TABS = [
  { key: "summary", label: "Summary" },
  { key: "methodology", label: "Methodology" },
  { key: "contributions", label: "Contributions" },
  { key: "limitations", label: "Limitations" },
  { key: "future_work", label: "Future Work" },
  { key: "literature_review", label: "Literature Review" },
  { key: "flashcards", label: "Flashcards" },
  { key: "quiz", label: "Quiz" },
  { key: "presentation", label: "Presentation" },
];

export default function ResultsPage() {
  const { paperId } = useParams();
  const navigate = useNavigate();

  const [paper, setPaper] = useState(null);
  const [activeTab, setActiveTab] = useState("summary");
  const [results, setResults] = useState({}); // feature -> data
  const [loadingFeature, setLoadingFeature] = useState(null);
  const [pageError, setPageError] = useState("");
  const [tabError, setTabError] = useState("");
  const [initializing, setInitializing] = useState(true);

  useEffect(() => {
    let isMounted = true;
    async function init() {
      try {
        const paperData = await getPaper(paperId);
        if (!isMounted) return;
        setPaper(paperData);

        const cached = await getAllAnalyses(paperId);
        if (!isMounted) return;
        setResults(cached.analyses || {});
      } catch (err) {
        if (isMounted) setPageError(getErrorMessage(err));
      } finally {
        if (isMounted) setInitializing(false);
      }
    }
    init();
    return () => {
      isMounted = false;
    };
  }, [paperId]);

  const loadFeature = useCallback(
    async (feature) => {
      if (results[feature] || loadingFeature) return;
      setTabError("");
      setLoadingFeature(feature);
      try {
        const res = await analyzeFeature(paperId, feature);
        setResults((prev) => ({ ...prev, [feature]: res.data }));
      } catch (err) {
        setTabError(getErrorMessage(err));
      } finally {
        setLoadingFeature(null);
      }
    },
    [paperId, results, loadingFeature]
  );

  useEffect(() => {
    if (paper && paper.status === "done") {
      loadFeature(activeTab);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab, paper]);

  if (initializing) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <Spinner label="Loading paper…" />
      </div>
    );
  }

  if (pageError) {
    return (
      <div className="mx-auto max-w-xl px-6 py-16">
        <ErrorBanner message={pageError} />
        <button
          onClick={() => navigate("/")}
          className="mt-6 rounded-lg bg-[#9a3412] px-4 py-2 text-sm text-white"
        >
          Upload a different paper
        </button>
      </div>
    );
  }

  const data = results[activeTab];
  const isLoading = loadingFeature === activeTab;

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <div className="mb-8 flex items-start justify-between gap-4">
        <div>
          <button
            onClick={() => navigate("/")}
            className="mb-3 text-sm text-[#9a8b78] hover:text-[#9a3412]"
          >
            ← Upload another paper
          </button>
          <h1 className="font-serif text-2xl font-semibold text-[#2b2118] sm:text-3xl">
            {paper?.original_filename}
          </h1>
          <p className="mt-1 text-sm text-[#9a8b78]">
            {paper?.page_count ? `${paper.page_count} pages` : ""}
          </p>
        </div>
      </div>

      <div className="mb-6 flex flex-wrap gap-2 border-b border-[#e4d9c5] pb-3">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`rounded-full px-4 py-1.5 text-sm transition ${
              activeTab === tab.key
                ? "bg-[#9a3412] text-white"
                : "bg-white text-[#6b5d4f] hover:bg-[#f1e9da]"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {tabError && (
        <div className="mb-4">
          <ErrorBanner message={tabError} onDismiss={() => setTabError("")} />
        </div>
      )}

      {isLoading && <Spinner label={`Generating ${activeTab.replace("_", " ")}…`} />}

      {!isLoading && data && (
        <>
          {activeTab === "flashcards" && (
            <FlashcardsView flashcards={data.flashcards} />
          )}
          {activeTab === "quiz" && <QuizView quiz={data.quiz} />}
          {activeTab === "presentation" && (
            <PresentationView slides={data.slides} />
          )}
          {!["flashcards", "quiz", "presentation"].includes(activeTab) && (
            <TextOrListView data={data} feature={activeTab} />
          )}
        </>
      )}

      {!isLoading && !data && !tabError && (
        <p className="text-[#9a8b78]">Nothing generated yet for this tab.</p>
      )}
    </div>
  );
}
