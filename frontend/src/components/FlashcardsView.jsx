import { useState } from "react";

export default function FlashcardsView({ flashcards }) {
  const [flipped, setFlipped] = useState({});

  if (!flashcards?.length) {
    return <p className="text-[#9a8b78]">No flashcards were generated.</p>;
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {flashcards.map((card, i) => {
        const isFlipped = !!flipped[i];
        return (
          <button
            key={i}
            onClick={() => setFlipped((f) => ({ ...f, [i]: !f[i] }))}
            className="min-h-[140px] rounded-xl border border-[#e4d9c5] bg-white p-5 text-left shadow-sm transition hover:border-[#cdb89a]"
          >
            <p className="mb-2 text-[10px] font-medium uppercase tracking-wide text-[#9a3412]">
              {isFlipped ? "Answer" : "Question"} · Card {i + 1}
            </p>
            <p className="text-sm text-[#2b2118]">
              {isFlipped ? card.answer : card.question}
            </p>
            <p className="mt-3 text-xs text-[#bdae98]">Click to flip</p>
          </button>
        );
      })}
    </div>
  );
}
