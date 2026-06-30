export default function TextOrListView({ data, feature }) {
  const value = data?.[feature];

  if (!value) {
    return <p className="text-[#9a8b78]">No content was generated.</p>;
  }

  if (Array.isArray(value)) {
    return (
      <ul className="space-y-3">
        {value.map((item, i) => (
          <li
            key={i}
            className="flex gap-3 rounded-xl border border-[#e4d9c5] bg-white p-4 text-[#2b2118] shadow-sm"
          >
            <span className="mt-1 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-[#9a3412]" />
            <span>{item}</span>
          </li>
        ))}
      </ul>
    );
  }

  return (
    <div className="rounded-xl border border-[#e4d9c5] bg-white p-6 leading-relaxed text-[#2b2118] shadow-sm">
      {String(value)
        .split(/\n+/)
        .filter(Boolean)
        .map((para, i) => (
          <p key={i} className={i > 0 ? "mt-3" : ""}>
            {para}
          </p>
        ))}
    </div>
  );
}
