"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(() => new QueryClient());
  const pathname = usePathname();

  return (
    <QueryClientProvider client={queryClient}>
      <div className="min-h-screen flex flex-col">
        <header className="bg-gray-900 text-white p-4 flex gap-6 items-center">
          <div className="font-bold text-xl">QueryLens AI</div>
          <nav className="flex gap-4">
            <Link
              href="/data-sources"
              className={`hover:text-gray-300 ${pathname === "/data-sources" ? "border-b-2" : ""}`}
            >
              Data Sources
            </Link>
            <Link
              href="/query-studio"
              className={`hover:text-gray-300 ${pathname === "/query-studio" ? "border-b-2" : ""}`}
            >
              Query Studio
            </Link>
          </nav>
        </header>
        <main className="flex-1 overflow-auto bg-gray-50">{children}</main>
      </div>
    </QueryClientProvider>
  );
}
