import React from "react";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline";
  size?: "sm" | "md" | "lg";
  children: React.ReactNode;
}

export function Button({
  variant = "primary",
  size = "md",
  className = "",
  children,
  ...props
}: ButtonProps) {
  const base =
    "inline-flex items-center justify-center rounded-lg font-bold uppercase tracking-wider transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed";

  const variants: Record<string, string> = {
    primary:
      "bg-[var(--bat-accent)] text-[#0a0e1a] hover:brightness-110 hover:shadow-[0_0_12px_var(--bat-accent)] hover:-translate-y-0.5 active:translate-y-0",
    secondary:
      "bg-[var(--joker-accent)] text-[#0a0e1a] hover:brightness-110 hover:shadow-[0_0_12px_rgba(57,255,20,0.4)] hover:-translate-y-0.5 active:translate-y-0",
    outline:
      "bg-transparent text-[var(--bat-text)] border border-[var(--color-border)] hover:bg-[var(--color-border)] hover:-translate-y-0.5 active:translate-y-0",
  };

  const sizes: Record<string, string> = {
    sm: "px-3 py-1.5 text-xs",
    md: "px-5 py-2.5 text-sm",
    lg: "px-8 py-3.5 text-base",
  };

  return (
    <button
      className={`${base} ${variants[variant]} ${sizes[size]} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}
