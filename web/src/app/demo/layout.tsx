import { Barlow, Barlow_Condensed } from "next/font/google";
import "./demo.css";

// The mechanic-shop pitch has its own look: a printed shop sheet, not the app. Barlow was
// drawn from licence plates and road signs, which is the world this page is talking to. Both
// faces are self-hosted at build time like the rest of the site's type.
const barlow = Barlow({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
  style: ["normal", "italic"],
  variable: "--sd-body",
  display: "swap",
});

const barlowCondensed = Barlow_Condensed({
  subsets: ["latin"],
  weight: ["500", "600", "700", "800"],
  variable: "--sd-display",
  display: "swap",
});

export default function DemoLayout({ children }: { children: React.ReactNode }) {
  return <div className={`${barlow.variable} ${barlowCondensed.variable}`}>{children}</div>;
}
