import { Children } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeRaw from "rehype-raw";
import type { Components } from "react-markdown";
import { ChartBlock, type ChartSpec } from "./ChartBlock";

/**
 * Renderizado de Markdown con soporte GFM (tablas, etc.) y HTML inline (p. ej. <br>).
 * rehype-raw permite que etiquetas como <br> se rendericen como saltos de línea.
 * Fase 5 — PRD_ui: tablas, código.
 */
const components: Components = {
  table: ({ children }) => (
    <div className="overflow-x-auto my-3 rounded-lg border border-slate-200">
      <table className="w-full border-collapse min-w-[200px]">{children}</table>
    </div>
  ),
  thead: ({ children }) => (
    <thead className="bg-slate-100 border-b border-slate-200">{children}</thead>
  ),
  tbody: ({ children }) => <tbody className="divide-y divide-slate-200">{children}</tbody>,
  tr: ({ children }) => (
    <tr className="even:bg-slate-50/50 hover:bg-slate-50/80 transition-colors">
      {children}
    </tr>
  ),
  th: ({ children }) => (
    <th className="text-left px-4 py-2 text-slate-800 font-medium text-sm">
      {children}
    </th>
  ),
  td: ({ children }) => (
    <td className="px-4 py-2 text-slate-700 text-sm">{children}</td>
  ),
  code: ({ className, children, ...props }) => {
    const isBlock = className?.includes("language-");
    const isChart = className?.includes("language-chart");
    if (isBlock && isChart) {
      const raw = typeof children === "string" ? children : Children.toArray(children).join("");
      try {
        const spec = JSON.parse(raw.trim()) as unknown;
        if (spec && typeof spec === "object" && "chartType" in spec && "data" in spec) {
          return <ChartBlock spec={spec as ChartSpec} />;
        }
      } catch {
        // JSON inválido: mostrar como código
      }
    }
    if (isBlock) {
      return (
        <code
          className="block p-3 rounded-lg bg-slate-100 border border-slate-200 text-sm font-mono text-slate-800 overflow-x-auto"
          {...props}
        >
          {children}
        </code>
      );
    }
    return (
      <code
        className="px-1.5 py-0.5 rounded bg-slate-100 border border-slate-200 font-mono text-sm text-slate-800"
        {...props}
      >
        {children}
      </code>
    );
  },
  pre: ({ children }) => (
    <pre className="my-2 rounded-lg overflow-hidden">{children}</pre>
  ),
  p: ({ children }) => <p className="my-2 text-sm text-slate-700">{children}</p>,
  ul: ({ children }) => (
    <ul className="my-2 list-disc list-outside pl-5 text-slate-700 text-sm space-y-1">
      {children}
    </ul>
  ),
  ol: ({ children }) => (
    <ol className="my-2 list-decimal list-outside pl-5 text-slate-700 text-sm space-y-1">
      {children}
    </ol>
  ),
  li: ({ children }) => (
    <li className="pl-0.5 [&>p]:my-0.5 [&>p:first-child]:mt-0 [&>p:last-child]:mb-0">
      {children}
    </li>
  ),
  strong: ({ children }) => (
    <strong className="font-semibold text-slate-800">{children}</strong>
  ),
  a: ({ href, children }) => (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="text-sky-600 hover:text-sky-700 underline"
    >
      {children}
    </a>
  ),
  img: ({ src, alt, ...props }) => {
    const normalizedSrc =
      src && typeof src === "string" && src.startsWith("data:")
        ? src.replace(/\s+/g, "")
        : src;
    return (
      <img
        src={normalizedSrc}
        alt={alt ?? ""}
        className="max-w-full h-auto rounded-lg border border-slate-200 my-2"
        {...props}
      />
    );
  },
  h1: ({ children }) => (
    <h1 className="text-lg font-bold text-slate-800 mt-3 mb-1">{children}</h1>
  ),
  h2: ({ children }) => (
    <h2 className="text-base font-bold text-slate-800 mt-3 mb-1">{children}</h2>
  ),
  h3: ({ children }) => (
    <h3 className="text-sm font-bold text-slate-800 mt-2 mb-1">{children}</h3>
  ),
};

interface MarkdownContentProps {
  content: string;
  className?: string;
}

export function MarkdownContent({ content, className = "" }: MarkdownContentProps) {
  return (
    <div className={`markdown-content ${className}`}>
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeRaw]} components={components}>
        {content}
      </ReactMarkdown>
    </div>
  );
}
