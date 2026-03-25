import type { Metadata } from "next";
import {
  Card,
  CardHeader,
  CardContent,
  CardFooter,
} from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";

export const metadata: Metadata = {
  title: "Pricing — Gotham Battleship",
  description: "Choose your plan to command the fleet.",
};

/* ── Tier data ── */

interface Feature {
  label: string;
  included: boolean;
}

interface Tier {
  name: string;
  price: string;
  period: string;
  description: string;
  buttonLabel: string;
  buttonVariant: "primary" | "secondary" | "outline";
  highlight: boolean;
  features: Feature[];
}

const tiers: Tier[] = [
  {
    name: "Free",
    price: "$0",
    period: "/month",
    description: "Perfect for casual commanders exploring Gotham waters.",
    buttonLabel: "Get Started",
    buttonVariant: "outline",
    highlight: false,
    features: [
      { label: "Single-player vs AI", included: true },
      { label: "Easy difficulty", included: true },
      { label: "Standard 10x10 board", included: true },
      { label: "Basic sound effects", included: true },
      { label: "Medium & Hard AI", included: false },
      { label: "Custom ship skins", included: false },
      { label: "Multiplayer battles", included: false },
      { label: "Priority support", included: false },
    ],
  },
  {
    name: "Pro",
    price: "$12",
    period: "/month",
    description: "For seasoned tacticians who demand the full arsenal.",
    buttonLabel: "Upgrade to Pro",
    buttonVariant: "primary",
    highlight: true,
    features: [
      { label: "Single-player vs AI", included: true },
      { label: "All difficulties", included: true },
      { label: "Standard 10x10 board", included: true },
      { label: "Premium sound effects", included: true },
      { label: "Medium & Hard AI", included: true },
      { label: "Custom ship skins", included: true },
      { label: "Multiplayer battles", included: false },
      { label: "Priority support", included: false },
    ],
  },
  {
    name: "Enterprise",
    price: "$49",
    period: "/month",
    description: "Command an entire fleet. Unlimited power for your organization.",
    buttonLabel: "Contact Sales",
    buttonVariant: "secondary",
    highlight: false,
    features: [
      { label: "Single-player vs AI", included: true },
      { label: "All difficulties", included: true },
      { label: "Custom board sizes", included: true },
      { label: "Premium sound effects", included: true },
      { label: "Medium & Hard AI", included: true },
      { label: "Custom ship skins", included: true },
      { label: "Multiplayer battles", included: true },
      { label: "Priority support", included: true },
    ],
  },
];

/* ── Comparison table data ── */

interface ComparisonRow {
  feature: string;
  free: string | boolean;
  pro: string | boolean;
  enterprise: string | boolean;
}

const comparisonRows: ComparisonRow[] = [
  { feature: "Players", free: "1", pro: "1", enterprise: "Unlimited" },
  { feature: "AI Difficulty Levels", free: "Easy", pro: "All", enterprise: "All + Custom" },
  { feature: "Board Size", free: "10x10", pro: "10x10", enterprise: "Custom" },
  { feature: "Sound Effects", free: "Basic", pro: "Premium", enterprise: "Premium" },
  { feature: "Ship Skins", free: false, pro: true, enterprise: true },
  { feature: "Multiplayer", free: false, pro: false, enterprise: true },
  { feature: "Leaderboards", free: false, pro: true, enterprise: true },
  { feature: "Analytics Dashboard", free: false, pro: "Basic", enterprise: "Advanced" },
  { feature: "API Access", free: false, pro: false, enterprise: true },
  { feature: "Custom Branding", free: false, pro: false, enterprise: true },
  { feature: "Support", free: "Community", pro: "Email", enterprise: "Priority 24/7" },
  { feature: "SLA", free: false, pro: false, enterprise: "99.9%" },
];

/* ── Helper: render comparison cell ── */

function ComparisonCell({ value }: { value: string | boolean }) {
  if (typeof value === "string") {
    return <span className="text-[var(--foreground)] text-sm">{value}</span>;
  }
  if (value) {
    return (
      <span className="text-[var(--bat-accent)] text-lg" aria-label="Included">
        &#10003;
      </span>
    );
  }
  return (
    <span className="text-[var(--state-miss)] text-lg" aria-label="Not included">
      &mdash;
    </span>
  );
}

/* ── Page component ── */

export default function PricingPage() {
  return (
    <main className="min-h-screen bg-[var(--color-bg)] text-[var(--foreground)]">
      {/* Hero / Heading */}
      <section className="mx-auto max-w-6xl px-4 pt-16 pb-12 text-center sm:px-6 lg:px-8">
        <p className="mb-3 text-sm font-bold uppercase tracking-[0.15em] text-[var(--bat-accent)]">
          Pricing
        </p>
        <h1 className="mb-4 text-4xl font-extrabold tracking-tight sm:text-5xl lg:text-6xl">
          Choose Your Battle Plan
        </h1>
        <p className="mx-auto max-w-2xl text-base text-[rgba(226,232,240,0.65)] sm:text-lg">
          Whether you&apos;re a lone vigilante or commanding an armada, we have
          the right plan for your mission in Gotham&apos;s waters.
        </p>
      </section>

      {/* Pricing Cards */}
      <section className="mx-auto max-w-6xl px-4 pb-20 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-3">
          {tiers.map((tier) => (
            <Card
              key={tier.name}
              variant={tier.highlight ? "highlight" : "default"}
              className={`relative flex flex-col hover:-translate-y-1 hover:shadow-[0_0_30px_rgba(0,0,0,0.6)] ${
                tier.highlight
                  ? "ring-2 ring-[var(--bat-accent)] md:-mt-4 md:mb-[-1rem] md:py-10"
                  : ""
              }`}
            >
              {tier.highlight && (
                <span className="absolute -top-3.5 left-1/2 -translate-x-1/2 rounded-full bg-[var(--bat-accent)] px-4 py-1 text-xs font-bold uppercase tracking-wider text-[#0a0e1a]">
                  Most Popular
                </span>
              )}

              <CardHeader>
                <h2 className="text-lg font-bold uppercase tracking-wider text-[var(--bat-text)]">
                  {tier.name}
                </h2>
                <div className="mt-3 flex items-baseline gap-1">
                  <span className="text-4xl font-extrabold text-[var(--foreground)]">
                    {tier.price}
                  </span>
                  <span className="text-sm text-[rgba(226,232,240,0.5)]">
                    {tier.period}
                  </span>
                </div>
                <p className="mt-2 text-sm text-[rgba(226,232,240,0.55)]">
                  {tier.description}
                </p>
              </CardHeader>

              <CardContent className="flex-1">
                <ul className="space-y-3">
                  {tier.features.map((f) => (
                    <li
                      key={f.label}
                      className={`flex items-center gap-2 text-sm ${
                        f.included
                          ? "text-[var(--bat-text)]"
                          : "text-[var(--state-miss)] line-through"
                      }`}
                    >
                      <span
                        className={`flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-xs font-bold ${
                          f.included
                            ? "bg-[rgba(245,197,24,0.15)] text-[var(--bat-accent)]"
                            : "bg-[rgba(71,85,105,0.2)] text-[var(--state-miss)]"
                        }`}
                      >
                        {f.included ? "\u2713" : "\u2715"}
                      </span>
                      {f.label}
                    </li>
                  ))}
                </ul>
              </CardContent>

              <CardFooter>
                <Button
                  variant={tier.buttonVariant}
                  size="lg"
                  className="w-full"
                >
                  {tier.buttonLabel}
                </Button>
              </CardFooter>
            </Card>
          ))}
        </div>
      </section>

      {/* Comparison Table */}
      <section className="mx-auto max-w-6xl px-4 pb-24 sm:px-6 lg:px-8">
        <h2 className="mb-8 text-center text-2xl font-extrabold tracking-tight sm:text-3xl">
          Compare Plans
        </h2>

        <div className="overflow-x-auto rounded-xl border-2 border-[var(--color-border)] bg-[var(--color-surface)] shadow-[0_0_20px_rgba(0,0,0,0.5)]">
          <table className="w-full min-w-[600px] text-left">
            <thead>
              <tr className="border-b-2 border-[var(--color-border)]">
                <th className="px-6 py-4 text-sm font-bold uppercase tracking-wider text-[rgba(226,232,240,0.5)]">
                  Feature
                </th>
                <th className="px-6 py-4 text-center text-sm font-bold uppercase tracking-wider text-[var(--bat-text)]">
                  Free
                </th>
                <th className="px-6 py-4 text-center text-sm font-bold uppercase tracking-wider text-[var(--bat-accent)]">
                  Pro
                </th>
                <th className="px-6 py-4 text-center text-sm font-bold uppercase tracking-wider text-[var(--joker-accent)]">
                  Enterprise
                </th>
              </tr>
            </thead>
            <tbody>
              {comparisonRows.map((row, i) => (
                <tr
                  key={row.feature}
                  className={`border-b border-[var(--color-border)] transition-colors hover:bg-[rgba(255,255,255,0.02)] ${
                    i % 2 === 0 ? "bg-[rgba(255,255,255,0.01)]" : ""
                  }`}
                >
                  <td className="px-6 py-3.5 text-sm font-medium text-[var(--bat-text)]">
                    {row.feature}
                  </td>
                  <td className="px-6 py-3.5 text-center">
                    <ComparisonCell value={row.free} />
                  </td>
                  <td className="px-6 py-3.5 text-center">
                    <ComparisonCell value={row.pro} />
                  </td>
                  <td className="px-6 py-3.5 text-center">
                    <ComparisonCell value={row.enterprise} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
