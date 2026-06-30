import { useState } from "react";

export default function QuizView({ quiz }) {
  const [answers, setAnswers] = useState({});
  const [submitted, setSubmitted] = useState(false);

  if (!quiz?.length) {
    return <p className="text-[#9a8b78]">No quiz questions were generated.</p>;
  }

  const score = quiz.reduce(
    (acc, q, i) => acc + (answers[i] === q.correct_answer ? 1 : 0),
    0
  );

  return (
    <div className="space-y-6">
      {quiz.map((q, i) => (
        <div
          key={i}
          className="rounded-xl border border-[#e4d9c5] bg-white p-5 shadow-sm"
        >
          <p className="mb-3 font-medium text-[#2b2118]">
            {i + 1}. {q.question}
          </p>
          <div className="grid gap-2">
            {q.options.map((opt, oi) => {
              const selected = answers[i] === opt;
              const isCorrect = opt === q.correct_answer;
              let style = "border-[#e4d9c5] hover:border-[#cdb89a]";
              if (submitted && isCorrect) {
                style = "border-green-400 bg-green-50";
              } else if (submitted && selected && !isCorrect) {
                style = "border-red-300 bg-red-50";
              } else if (selected) {
                style = "border-[#9a3412] bg-[#fbeee4]";
              }
              return (
                <button
                  key={oi}
                  disabled={submitted}
                  onClick={() => setAnswers((a) => ({ ...a, [i]: opt }))}
                  className={`rounded-lg border px-4 py-2 text-left text-sm text-[#2b2118] transition ${style}`}
                >
                  {opt}
                </button>
              );
            })}
          </div>
          {submitted && (
            <p className="mt-3 text-sm text-[#6b5d4f]">
              <span className="font-medium text-[#2b2118]">Explanation: </span>
              {q.explanation}
            </p>
          )}
        </div>
      ))}

      <div className="flex items-center gap-4">
        {!submitted ? (
          <button
            onClick={() => setSubmitted(true)}
            className="rounded-lg bg-[#9a3412] px-5 py-2 text-sm font-medium text-white hover:bg-[#7c2a0e]"
          >
            Submit answers
          </button>
        ) : (
          <>
            <p className="text-sm font-medium text-[#2b2118]">
              Score: {score} / {quiz.length}
            </p>
            <button
              onClick={() => {
                setSubmitted(false);
                setAnswers({});
              }}
              className="rounded-lg border border-[#e4d9c5] px-4 py-2 text-sm text-[#2b2118] hover:border-[#cdb89a]"
            >
              Retake quiz
            </button>
          </>
        )}
      </div>
    </div>
  );
}
