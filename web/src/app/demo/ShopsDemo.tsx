import Link from "next/link";
import copy from "./copy.json";

// The pitch for mechanic shops, in English at /demo and Spanish at /demo/es.
//
// Every word comes from copy.json, which the printed one-pager and the film
// (demo-video/shops) are built from too, so the three cannot drift apart. The screens are
// drawn in the page rather than photographed, which keeps them sharp at any size and lets the
// Spanish page show Spanish screens.

export type Lang = "en" | "es";
type Copy = (typeof copy)["en"];

const EMAIL = "anthony@mattricks.net";

// The pitch film is being remade. Set this to true once warrant-shops-{en,es}.mp4 and their
// poster .jpg files are back in web/public/demo, and the film section, its button and its
// downloads return.
const FILM_READY = false;

const Ck = () => (
  <svg className="sd-ck" viewBox="0 0 12 12" aria-hidden="true">
    <path d="M2 6.4l2.6 2.6L10 3.4" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

const Mark = () => (
  <svg className="sd-mark" viewBox="0 0 16 16" aria-hidden="true">
    <circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" strokeWidth="2" />
    <path d="M4.6 8.3l2.3 2.3 4.5-4.8" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

const Car = () => (
  <svg className="sd-car" viewBox="0 0 64 26" aria-hidden="true">
    <path d="M2 19v-5c0-2 1-3.200 3-3.600l9-1.600 6.200-5.800c1-1 2.200-1.500 3.600-1.500h15.400c2 0 3.600.7 4.900 2l5.100 5.300 8.800 1.600c2 .4 3 1.600 3 3.600v5h-5.500a5.500 5.500 0 0 0-11 0h-21a5.500 5.500 0 0 0-11 0z" />
    <circle cx="16" cy="19.500" r="4.200" /><circle cx="48" cy="19.500" r="4.200" />
  </svg>
);

/** The five phone screens, one per stop. Example data, said so in the footer. */
function Screen({ n, c }: { n: number; c: Copy }) {
  if (n === 1) return (
    <div className="sd-scr">
      <div className="sd-plate">KXTR 42</div>
      <div className="sd-scr__n">{c.veh}, {c.km}</div>
      <div className="sd-code"><b>P0301</b>{c.p1_c1}</div>
      <div className="sd-code"><b>C0035</b>{c.p1_c2}</div>
      <div className="sd-ok sd-end"><Ck />{c.p1_ok}</div>
    </div>
  );
  if (n === 2) return (
    <div className="sd-scr">
      <div className="sd-scr__n">{c.p2_n}</div>
      <div className="sd-scr__t">{c.p2_t}</div>
      <div className="sd-photo"><div className="sd-box">{c.p2_box}<b>BP-4417-F</b></div></div>
      <div className="sd-ok"><Ck />{c.p2_ok1}</div>
      <div className="sd-ok"><Ck />{c.p2_ok2}</div>
    </div>
  );
  if (n === 3) return (
    <div className="sd-scr">
      <div className="sd-scr__n">{c.p3_n}</div>
      <div className="sd-scr__t">{c.p3_t}</div>
      <div className="sd-read">110 <small>Nm</small></div>
      <div className="sd-scr__n">{c.p3_spec}<br />{c.p3_src}</div>
      <div className="sd-ok sd-end"><Ck />{c.p3_ok}</div>
    </div>
  );
  if (n === 4) return (
    <div className="sd-scr">
      <div className="sd-scr__t">{c.p4_t}</div>
      <div className="sd-steps">
        {[c.p4_1, c.p4_2, c.p4_3, c.p4_4, c.p4_5].map((s) => <span key={s}><Ck />{s}</span>)}
      </div>
      <div className="sd-stamp">{c.p4_seal}</div>
    </div>
  );
  return (
    <div className="sd-scr">
      <div className="sd-cal">
        <div className="sd-day"><i>{c.p5_mon}</i><b>{c.p5_day}</b></div>
        <div><div className="sd-scr__t">{c.p5_t}</div><div className="sd-scr__n">{c.p5_at}</div></div>
      </div>
      <div className="sd-press">{c.p5_btn}</div>
      <div className="sd-ok sd-end"><Ck />{c.p5_ok}</div>
    </div>
  );
}

export function ShopsDemo({ lang }: { lang: Lang }) {
  const c: Copy = copy[lang];
  const other: Lang = lang === "en" ? "es" : "en";
  const here = lang === "en" ? "/demo" : "/demo/es";
  const there = lang === "en" ? "/demo/es" : "/demo";
  const pdf = lang === "en" ? "/demo/warrant-mechanic-shops-en.pdf" : "/demo/warrant-talleres-mecanicos-es.pdf";
  const mail = `mailto:${EMAIL}?subject=${encodeURIComponent(c.pg_mail_subject)}`;

  const stops = [
    [c.s1, c.d1], [c.s2, c.d2], [c.s3, c.d3], [c.s4, c.d4], [c.s5, c.d5],
  ] as const;
  const worries = [[c.w1, c.a1], [c.w2, c.a2], [c.w3, c.a3]] as const;
  const crew = [
    { name: c.o_n1, jobs: 14, first: 98, time: 46 },
    { name: c.o_n2, jobs: 11, first: 100, time: 52 },
    { name: c.o_n3, jobs: 12, first: 81, time: 38 },
  ];
  const history = [[c.c_r1d, c.c_r1], [c.c_r2d, c.c_r2], [c.c_r3d, c.c_r3]] as const;
  const faq = [[c.q1, c.r1], [c.q2, c.r2], [c.q3, c.r3], [c.q4, c.r4], [c.q5, c.r5]] as const;
  const files = [
    { href: "/demo/warrant-mechanic-shops-en.pdf", label: c.pg_dl_pdf_en, kind: "PDF" },
    { href: "/demo/warrant-talleres-mecanicos-es.pdf", label: c.pg_dl_pdf_es, kind: "PDF" },
    ...(FILM_READY ? [
      { href: "/demo/warrant-shops-en.mp4", label: c.pg_dl_film_en, kind: "MP4" },
      { href: "/demo/warrant-shops-es.mp4", label: c.pg_dl_film_es, kind: "MP4" },
    ] : []),
  ];

  return (
    <div className="sd" lang={lang}>
      <header className="sd-top">
        <div className="sd-wrap">
          <div className="sd-bar">
            <Link href={here} className="sd-brand"><Mark /><b>Warrant</b><span>{c.tag}</span></Link>
            <Link href={there} className="sd-lang" hrefLang={other} lang={other}>{c.pg_lang}</Link>
          </div>
          <h1><span>{c.h1a}</span> <span>{c.h1b}</span></h1>
          <div className="sd-lede">
            <div>
              <p>{c.sub}</p>
              <div className="sd-acts">
                {FILM_READY ? <a className="sd-btn" href="#film">{c.pg_watch}</a> : null}
                <a className={FILM_READY ? "sd-btn sd-btn--line" : "sd-btn"} href={pdf} download>{c.pg_get}</a>
              </div>
            </div>
            <dl className="sd-worries">
              {worries.map(([w, a]) => (
                <div key={w}><dt>{w}</dt><dd>{a}</dd></div>
              ))}
            </dl>
          </div>
        </div>
      </header>

      <main>
        {FILM_READY ? (
          <section className="sd-sec sd-wrap" id="film">
            <h2>{c.pg_film_h}</h2>
            <p className="sd-note">{c.pg_film_p}</p>
            <video className="sd-film" controls playsInline preload="none" poster={`/demo/warrant-shops-${lang}.jpg`}>
              <source src={`/demo/warrant-shops-${lang}.mp4`} type="video/mp4" />
            </video>
            <p className="sd-under"><a href={`${there}#film`} lang={other}>{c.pg_other_film}</a></p>
          </section>
        ) : null}

        <section className="sd-sec sd-wrap" id="loop">
          <h2>{c.pg_loop_h}</h2>
          <p className="sd-note">{c.pg_loop_p}</p>
          <div className="sd-loop">
            <ol className="sd-stops">
              {stops.map(([title, text], i) => (
                <li key={title}>
                  <span className="sd-node" aria-hidden="true">{i + 1}</span>
                  <div className="sd-stop">
                    <h3>{title}</h3>
                    <Screen n={i + 1} c={c} />
                    <p>{text}</p>
                  </div>
                </li>
              ))}
            </ol>
            <p className="sd-back"><Car /><span>{c.back}</span></p>
          </div>
        </section>

        <section className="sd-sec sd-wrap sd-pair">
          <div>
            <h2>{c.o_h}</h2>
            <p className="sd-note">{c.o_p}</p>
            <table className="sd-table">
              <thead><tr><th>{c.o_c1}</th><th>{c.o_c2}</th><th>{c.o_c3}</th><th>{c.o_c4}</th></tr></thead>
              <tbody>
                {crew.map((m) => (
                  <tr key={m.name}>
                    <td>{m.name}</td>
                    <td>{m.jobs}</td>
                    <td className={m.first < 90 ? "sd-low" : undefined}>
                      <span className="sd-meter" aria-hidden="true"><u style={{ width: `${m.first}%` }} /></span>{m.first}%
                    </td>
                    <td>{m.time} {c.min}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="sd-flag">{c.o_flag}</p>
          </div>
          <div>
            <h2>{c.c_h}</h2>
            <p className="sd-note">{c.c_p}</p>
            <div className="sd-hist">
              <div className="sd-hist__h"><span className="sd-plate">KXTR 42</span><span>{c.c_card}</span><span>{c.veh}</span></div>
              {history.map(([date, what]) => (
                <div className="sd-row" key={date}><span>{date}</span><b>{what}</b><em><Ck />{c.c_ver}</em></div>
              ))}
              <div className="sd-by">{c.c_by}</div>
            </div>
          </div>
        </section>

        <section className="sd-sec sd-wrap">
          <div className="sd-codes">
            <h2>{c.n_h}</h2>
            <div className="sd-flow">
              <div className="sd-flow__bad"><b>{c.n_b}</b>{c.n_bt}</div>
              <div><b>{c.n_m}</b>{c.n_mt}</div>
              <div className="sd-flow__good"><b>{c.n_a}</b>{c.n_at}</div>
            </div>
            <p>{c.n_p}</p>
          </div>
        </section>

        <section className="sd-sec sd-wrap">
          <h2>{c.st_h}</h2>
          <ol className="sd-start">
            {[c.st_1, c.st_2, c.st_3].map((s) => <li key={s}>{s}</li>)}
          </ol>
          <p className="sd-own"><Ck />{c.st_own}</p>
        </section>

        <section className="sd-sec sd-wrap sd-faq">
          <h2>{c.pg_faq_h}</h2>
          {faq.map(([q, r]) => (
            <details key={q}><summary>{q}</summary><p>{r}</p></details>
          ))}
        </section>

        <section className="sd-sec sd-wrap" id="downloads">
          <h2>{c.pg_dl_h}</h2>
          <p className="sd-note">{FILM_READY ? c.pg_dl_p : c.pg_dl_p_nofilm}</p>
          <ul className="sd-files">
            {files.map((f) => (
              <li key={f.href}><a href={f.href} download><span>{f.label}</span><i>{f.kind}</i></a></li>
            ))}
          </ul>
        </section>
      </main>

      <footer className="sd-ask">
        <div className="sd-wrap">
          <h2>{c.cta_h}</h2>
          <p>{c.cta_p}</p>
          <div className="sd-acts">
            <a className="sd-btn" href={mail}>{c.pg_cta_btn}</a>
            <span className="sd-who"><b>Anthony Tedesco</b> <a href={mail}>{EMAIL}</a></span>
          </div>
          <p className="sd-fine">{c.foot} <Link href="/">{c.pg_home}</Link></p>
        </div>
      </footer>
    </div>
  );
}
