import { NotFoundBody } from "@/components/NotFoundBody";
import { cardNotFoundMetadata } from "@/lib/cardNotFoundMetadata";

export const metadata = cardNotFoundMetadata;

export default function CardNotFound() {
  return <NotFoundBody kind="card" />;
}
