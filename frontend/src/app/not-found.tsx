import type { Metadata } from "next";
import { NotFoundBody } from "@/components/NotFoundBody";
import { serverCopy } from "@/lib/serverCopy";

/** `robots: null` for the same reason as cardNotFoundMetadata: Next adds the noindex tag itself. */
export async function generateMetadata(): Promise<Metadata> {
  const { L } = await serverCopy();
  return {
    title: L("找不到這個頁面", "Page not found"),
    description: L("這個網址沒有內容。", "There is nothing at this address."),
    robots: null,
  };
}

export default function NotFound() {
  return <NotFoundBody />;
}
