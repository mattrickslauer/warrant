import type { Metadata } from "next";
import copy from "../copy.json";
import { ShopsDemo } from "../ShopsDemo";

export const metadata: Metadata = {
  title: copy.es.pg_title,
  description: copy.es.sub,
  alternates: { canonical: "/demo/es", languages: { en: "/demo", es: "/demo/es" } },
  openGraph: {
    title: `${copy.es.h1a} ${copy.es.h1b}`,
    description: copy.es.sub,
    url: "/demo/es",
    locale: "es_CL",
    images: [{ url: "/demo/warrant-shops-es.jpg", width: 1920, height: 1080, alt: copy.es.back }],
  },
};

export default function DemoEs() {
  return <ShopsDemo lang="es" />;
}
