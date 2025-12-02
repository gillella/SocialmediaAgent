"use client";

import React from "react";
import { motion } from "framer-motion";
import {
  TrendingUp,
  TrendingDown,
  Minus,
  Eye,
  Heart,
  MousePointer,
  Share2,
  Users,
  BarChart2,
} from "lucide-react";

interface MetricsCardProps {
  label: string;
  value: number | string;
  unit?: string;
  change?: {
    value: number;
    period: string;
    direction: "up" | "down" | "neutral";
  };
  sparkline?: number[];
  icon?: string;
  onAction?: (action: string, data: any) => void;
}

const ICONS: Record<string, React.ElementType> = {
  eye: Eye,
  heart: Heart,
  click: MousePointer,
  share: Share2,
  users: Users,
  chart: BarChart2,
  "trending-up": TrendingUp,
  "trending-down": TrendingDown,
};

export function MetricsCard({
  label,
  value,
  unit,
  change,
  sparkline,
  icon = "chart",
}: MetricsCardProps) {
  const Icon = ICONS[icon] || BarChart2;
  
  const TrendIcon =
    change?.direction === "up"
      ? TrendingUp
      : change?.direction === "down"
      ? TrendingDown
      : Minus;

  const trendColor =
    change?.direction === "up"
      ? "text-emerald-500"
      : change?.direction === "down"
      ? "text-red-500"
      : "text-slate-500";

  const trendBg =
    change?.direction === "up"
      ? "bg-emerald-50"
      : change?.direction === "down"
      ? "bg-red-50"
      : "bg-slate-50";

  const formattedValue =
    typeof value === "number" ? value.toLocaleString() : value;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-xl border bg-card p-4 hover:shadow-md transition-shadow"
    >
      <div className="flex items-start justify-between mb-3">
        <div className="p-2 rounded-lg bg-primary/10">
          <Icon className="w-5 h-5 text-primary" />
        </div>
        {change && (
          <div
            className={`flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${trendColor} ${trendBg}`}
          >
            <TrendIcon className="w-3 h-3" />
            <span>
              {change.direction === "down" ? "-" : "+"}
              {Math.abs(change.value)}
              {unit === "%" ? "%" : ""}
            </span>
          </div>
        )}
      </div>

      <div className="mb-1">
        <span className="text-3xl font-bold">{formattedValue}</span>
        {unit && <span className="text-lg text-muted-foreground ml-1">{unit}</span>}
      </div>

      <p className="text-sm text-muted-foreground">{label}</p>

      {change && (
        <p className="text-xs text-muted-foreground mt-2">{change.period}</p>
      )}

      {/* Mini sparkline */}
      {sparkline && sparkline.length > 0 && (
        <div className="mt-4 flex items-end gap-0.5 h-8">
          {sparkline.map((val, i) => {
            const max = Math.max(...sparkline);
            const height = (val / max) * 100;
            return (
              <motion.div
                key={i}
                initial={{ height: 0 }}
                animate={{ height: `${height}%` }}
                transition={{ delay: i * 0.05 }}
                className="flex-1 bg-primary/30 rounded-t"
              />
            );
          })}
        </div>
      )}
    </motion.div>
  );
}

export default MetricsCard;

