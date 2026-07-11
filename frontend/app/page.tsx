/**
 * Landing route for the Athlord dashboard.
 *
 * Phase 2 provides the app shell; the coach/athlete/medical dashboards, interactive video,
 * skeleton overlays, and scientific reasoning timelines are built in Phase 9.
 */
export default function Home() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center gap-6 px-6">
      <p className="text-sm uppercase tracking-widest text-signal">
        Research Driven Sports Intelligence
      </p>
      <h1 className="text-5xl font-bold">ATHLORD</h1>
      <p className="text-lg text-slate-300">
        A scientific sports intelligence platform that reconstructs the full causal chain behind
        every athletic movement and explains it through physics, biology, biomechanics,
        neuroscience, and decision science.
      </p>
      <p className="text-sm text-slate-500">
        Dashboard shell scaffolded in Phase 2. Interactive analysis views arrive in Phase 9.
      </p>
    </main>
  );
}
