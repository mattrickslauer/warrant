import type { Metadata } from "next";
import copy from "./copy.json";
import { ShopsDemo } from "./ShopsDemo";

export const metadata: Metadata = {
  title: copy.en.pg_title,
  description: copy.en.sub,
  alternates: { canonical: "/demo", languages: { en: "/demo", es: "/demo/es" } },
  openGraph: {
    title: `${copy.en.h1a} ${copy.en.h1b}`,
    description: copy.en.sub,
    url: "/demo",
    images: [{ url: "/demo/warrant-shops-en.jpg", width: 1920, height: 1080, alt: copy.en.back }],
  },
};

export default function Demo() {
  return <ShopsDemo lang="en" />;
}
