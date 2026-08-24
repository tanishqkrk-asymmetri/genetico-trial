import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function NotFound() {
  return (
    <main className="relative flex min-h-[calc(100vh-8rem)] flex-1 flex-col items-center justify-center overflow-hidden px-6 py-24 sm:px-10">
      <div className="relative z-10 mx-auto flex max-w-2xl flex-col items-center text-center">
        <p className="t-eyebrow text-accent mb-5">404</p>
        <h1 className="t-heading text-balance text-white">Page not found</h1>
        <p className="t-subhead mt-5 text-base leading-relaxed text-white/60 sm:text-[1rem]">
          The page you are looking for does not exist or has been moved.
        </p>
        <Link
          href="/"
          className="bg-brand mt-10 inline-flex items-center gap-2 rounded-lg border border-white/10 px-6 py-3 text-sm font-medium text-white transition-colors hover:bg-[#01356b]"
        >
          <ArrowLeft size={16} strokeWidth={2} />
          Back to home
        </Link>
      </div>
    </main>
  );
}
