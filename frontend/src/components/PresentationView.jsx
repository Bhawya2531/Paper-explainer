import { useState } from "react";

export default function PresentationView({ slides }) {
  const [index, setIndex] = useState(0);

  if (!slides?.length) {
    return <p className="text-[#9a8b78]">No slides were generated.</p>;
  }

  const slide = slides[index];

  return (
    <div>
      <div className="aspect-[16/9] w-full rounded-2xl border border-[#e4d9c5] bg-white p-8 shadow-sm sm:p-12">
        <p className="mb-4 text-[10px] font-medium uppercase tracking-[0.2em] text-[#9a3412]">
          Slide {index + 1} of {slides.length}
        </p>
        <h3 className="mb-6 font-serif text-2xl font-semibold text-[#2b2118] sm:text-3xl">
          {slide.title}
        </h3>
        <ul className="space-y-3">
          {slide.bullets?.map((bullet, i) => (
            <li key={i} className="flex gap-3 text-[#3d3024] sm:text-lg">
              <span className="mt-1 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-[#9a3412]" />
              <span>{bullet}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="mt-4 flex items-center justify-between">
        <button
          onClick={() => setIndex((i) => Math.max(0, i - 1))}
          disabled={index === 0}
          className="rounded-lg border border-[#e4d9c5] px-4 py-2 text-sm text-[#2b2118] disabled:opacity-40"
        >
          ← Previous
        </button>
        <div className="flex gap-1.5">
          {slides.map((_, i) => (
            <button
              key={i}
              onClick={() => setIndex(i)}
              className={`h-1.5 w-6 rounded-full transition ${
                i === index ? "bg-[#9a3412]" : "bg-[#e4d9c5]"
              }`}
              aria-label={`Go to slide ${i + 1}`}
            />
          ))}
        </div>
        <button
          onClick={() => setIndex((i) => Math.min(slides.length - 1, i + 1))}
          disabled={index === slides.length - 1}
          className="rounded-lg border border-[#e4d9c5] px-4 py-2 text-sm text-[#2b2118] disabled:opacity-40"
        >
          Next →
        </button>
      </div>
    </div>
  );
}
