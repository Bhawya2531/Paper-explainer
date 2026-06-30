export default function Spinner({ label }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-10 text-[#5b4636]">
      <div className="h-8 w-8 animate-spin rounded-full border-2 border-[#e4d9c5] border-t-[#9a3412]" />
      {label && <p className="text-sm">{label}</p>}
    </div>
  );
}
