import { useEffect, useRef, useState } from "react";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarController,
  BarElement,
  LineController,
  LineElement,
  PointElement,
  PieController,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  type ChartType,
} from "chart.js";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarController,
  BarElement,
  LineController,
  LineElement,
  PointElement,
  PieController,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

/** Paleta design system (sky/slate) para series. */
const CHART_COLORS = [
  "rgb(2, 132, 199)",   // sky-600
  "rgb(14, 165, 233)", // sky-500
  "rgb(56, 189, 248)", // sky-400
  "rgb(100, 116, 139)", // slate-500
  "rgb(71, 85, 105)",  // slate-600
  "rgb(51, 65, 85)",   // slate-700
];

export interface ChartSpec {
  chartType: "bar" | "line" | "pie";
  title?: string;
  data: {
    labels: string[];
    datasets: Array<{ label: string; data: number[] }>;
  };
}

function isValidSpec(obj: unknown): obj is ChartSpec {
  if (!obj || typeof obj !== "object") return false;
  const o = obj as Record<string, unknown>;
  if (!["bar", "line", "pie"].includes(o.chartType as string)) return false;
  if (!o.data || typeof o.data !== "object") return false;
  const d = o.data as Record<string, unknown>;
  if (!Array.isArray(d.labels) || !Array.isArray(d.datasets)) return false;
  if (d.datasets.some((s: unknown) => !s || typeof (s as Record<string, unknown>).label !== "string" || !Array.isArray((s as Record<string, unknown>).data))) return false;
  return true;
}

interface ChartBlockProps {
  spec: ChartSpec;
  className?: string;
  /** Si true, se renderiza en tamaño grande (para modal). Sin botón "Ver en grande". */
  variant?: "inline" | "modal";
}

/**
 * Renderiza una gráfica a partir de un spec JSON (F6 — opción 1).
 * Tipos: bar, line, pie. Colores del design system.
 * Inline: muestra botón "Ver en grande" que abre la gráfica en un modal.
 */
export function ChartBlock({ spec, className = "", variant = "inline" }: ChartBlockProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const chartRef = useRef<ChartJS | null>(null);
  const [modalOpen, setModalOpen] = useState(false);

  const specKey = isValidSpec(spec) ? JSON.stringify(spec) : "";

  useEffect(() => {
    if (!specKey) return;

    let cancelled = false;
    const specParsed = JSON.parse(specKey) as ChartSpec;

    const run = () => {
      const canvas = canvasRef.current;
      if (!canvas || cancelled) return;
      if (chartRef.current) {
        chartRef.current.destroy();
        chartRef.current = null;
      }

      const { chartType, title, data } = specParsed;
      const datasets = data.datasets.map((ds, i) => {
        const color = CHART_COLORS[i % CHART_COLORS.length];
        const n = chartType === "pie" ? ds.data.length : 0;
        const pieColors = n > 0 ? Array.from({ length: n }, (_, j) => CHART_COLORS[j % CHART_COLORS.length]) : [];
        const base = {
          label: ds.label,
          data: ds.data,
          borderColor: chartType === "pie" ? "rgb(226, 232, 240)" : color,
          backgroundColor:
            chartType === "pie"
              ? pieColors.slice(0, n)
              : color.replace("rgb", "rgba").replace(")", ", 0.7)"),
        };
        if (chartType === "line") {
          return { ...base, fill: false, tension: 0.2 };
        }
        return base;
      });

      const config = {
        type: chartType as ChartType,
        data: { labels: data.labels, datasets },
        options: {
          responsive: true,
          maintainAspectRatio: true,
          aspectRatio: 2,
          plugins: {
            legend: { position: "top" as const },
            title: title ? { display: true, text: title } : {},
          },
        },
      };

      if (!cancelled) chartRef.current = new ChartJS(canvas, config);
    };

    const id = setTimeout(run, 0);
    return () => {
      cancelled = true;
      clearTimeout(id);
      chartRef.current?.destroy();
      chartRef.current = null;
    };
  }, [specKey]);

  if (!isValidSpec(spec)) {
    return (
      <div className={`rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800 ${className}`}>
        No se pudo mostrar la gráfica (datos inválidos).
      </div>
    );
  }

  const chartHeight = variant === "modal" ? "min-h-[70vh] h-[70vh]" : "h-[364px]";
  const chartWidth = variant === "inline" ? "w-[80%] min-w-[320px]" : "w-full";

  return (
    <>
      <div className={`${variant === "inline" ? "my-3 " : ""}${chartWidth} rounded-xl border border-slate-200 bg-white p-4 shadow-sm ${className}`}>
        <div className={`relative w-full ${chartHeight}`}>
          <canvas ref={canvasRef} />
        </div>
        {variant === "inline" && (
          <button
            type="button"
            onClick={() => setModalOpen(true)}
            className="mt-2 p-1.5 rounded-lg text-slate-500 hover:text-sky-600 hover:bg-sky-50 transition-colors"
            aria-label="Ver en grande"
            title="Ver en grande"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden>
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3.75 3.75v4.5m0-4.5h4.5m-4.5 0L9 9m-5.25 15v-4.5m0 4.5h4.5m-4.5 0L9 15m10.5-11.25v4.5m0-4.5h-4.5m4.5 0L15 9m5.25 15v-4.5m0 4.5h-4.5m4.5 0L15 15" />
            </svg>
          </button>
        )}
      </div>

      {variant === "inline" && modalOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50"
          role="dialog"
          aria-modal="true"
          aria-label="Gráfica en pantalla completa"
        >
          <div className="bg-white rounded-xl shadow-2xl w-full max-w-[90vw] max-h-[90vh] flex flex-col overflow-hidden">
            <div className="flex justify-end p-2 border-b border-slate-200">
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                className="p-2 rounded-lg text-slate-500 hover:text-slate-700 hover:bg-slate-100 transition-colors"
                aria-label="Cerrar"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="flex-1 min-h-0 p-4">
              <ChartBlock spec={spec} variant="modal" />
            </div>
          </div>
        </div>
      )}
    </>
  );
}
