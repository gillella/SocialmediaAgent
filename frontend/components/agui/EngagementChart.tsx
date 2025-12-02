"use client";

import React, { useMemo } from "react";
import { motion } from "framer-motion";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { TrendingUp, TrendingDown, Lightbulb, AlertCircle } from "lucide-react";

interface DataPoint {
  date: string;
  impressions: number;
  engagements: number;
  clicks: number;
  shares: number;
  engagement_rate?: number;
}

interface Insight {
  type: "trend" | "peak" | "anomaly" | "recommendation";
  message: string;
  dataPoint?: number;
}

interface EngagementChartProps {
  data?: DataPoint[];
  chartType?: "line" | "bar" | "area";
  timeRange?: string;
  insights?: Insight[];
  showTrendline?: boolean;
  comparePeriod?: boolean;
  onAction?: (action: string, data: any) => void;
}

const INSIGHT_ICONS: Record<string, React.ElementType> = {
  trend: TrendingUp,
  peak: TrendingUp,
  anomaly: AlertCircle,
  recommendation: Lightbulb,
};

const INSIGHT_COLORS: Record<string, string> = {
  trend: "text-blue-500 bg-blue-50 border-blue-200",
  peak: "text-emerald-500 bg-emerald-50 border-emerald-200",
  anomaly: "text-amber-500 bg-amber-50 border-amber-200",
  recommendation: "text-purple-500 bg-purple-50 border-purple-200",
};

// Mock data for demo
const MOCK_DATA: DataPoint[] = Array.from({ length: 7 }, (_, i) => {
  const date = new Date();
  date.setDate(date.getDate() - (6 - i));
  return {
    date: date.toISOString().split("T")[0],
    impressions: Math.floor(1000 + Math.random() * 2000),
    engagements: Math.floor(100 + Math.random() * 300),
    clicks: Math.floor(50 + Math.random() * 150),
    shares: Math.floor(10 + Math.random() * 50),
  };
});

export function EngagementChart({
  data = MOCK_DATA,
  chartType = "area",
  timeRange = "7d",
  insights = [],
  showTrendline = true,
  onAction,
}: EngagementChartProps) {
  const chartData = useMemo(() => {
    return data.map((d) => ({
      ...d,
      name: new Date(d.date).toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
      }),
    }));
  }, [data]);

  const totals = useMemo(() => {
    return {
      impressions: data.reduce((sum, d) => sum + d.impressions, 0),
      engagements: data.reduce((sum, d) => sum + d.engagements, 0),
      clicks: data.reduce((sum, d) => sum + d.clicks, 0),
      shares: data.reduce((sum, d) => sum + d.shares, 0),
    };
  }, [data]);

  const avgEngagementRate = useMemo(() => {
    return (
      (totals.engagements / totals.impressions) * 100 || 0
    ).toFixed(2);
  }, [totals]);

  return (
    <div className="rounded-xl border bg-card overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b bg-muted/30">
        <div>
          <h3 className="font-medium">Engagement Overview</h3>
          <p className="text-sm text-muted-foreground">
            Last {timeRange.replace("d", " days")}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {["7d", "30d", "90d"].map((range) => (
            <button
              key={range}
              onClick={() => onAction?.("change_range", { range })}
              className={`px-3 py-1 rounded-lg text-sm transition-colors ${
                timeRange === range
                  ? "bg-primary text-primary-foreground"
                  : "hover:bg-muted"
              }`}
            >
              {range}
            </button>
          ))}
        </div>
      </div>

      {/* Summary stats */}
      <div className="grid grid-cols-4 gap-4 p-4 border-b">
        {[
          { label: "Impressions", value: totals.impressions, icon: "👁️" },
          { label: "Engagements", value: totals.engagements, icon: "❤️" },
          { label: "Clicks", value: totals.clicks, icon: "🔗" },
          { label: "Avg. Rate", value: `${avgEngagementRate}%`, icon: "📈" },
        ].map((stat) => (
          <div key={stat.label} className="text-center">
            <div className="text-2xl mb-1">{stat.icon}</div>
            <div className="text-xl font-bold">
              {typeof stat.value === "number"
                ? stat.value.toLocaleString()
                : stat.value}
            </div>
            <div className="text-xs text-muted-foreground">{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Chart */}
      <div className="p-4">
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="colorImpressions" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#8884d8" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#8884d8" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="colorEngagements" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#82ca9d" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#82ca9d" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis
              dataKey="name"
              tick={{ fontSize: 12 }}
              className="text-muted-foreground"
            />
            <YAxis tick={{ fontSize: 12 }} className="text-muted-foreground" />
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(var(--card))",
                border: "1px solid hsl(var(--border))",
                borderRadius: "8px",
              }}
            />
            <Legend />
            <Area
              type="monotone"
              dataKey="impressions"
              stroke="#8884d8"
              fillOpacity={1}
              fill="url(#colorImpressions)"
              name="Impressions"
            />
            <Area
              type="monotone"
              dataKey="engagements"
              stroke="#82ca9d"
              fillOpacity={1}
              fill="url(#colorEngagements)"
              name="Engagements"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      {/* Insights */}
      {insights.length > 0 && (
        <div className="px-4 pb-4">
          <h4 className="text-sm font-medium mb-3 flex items-center gap-2">
            <Lightbulb className="w-4 h-4 text-primary" />
            AI Insights
          </h4>
          <div className="space-y-2">
            {insights.map((insight, index) => {
              const Icon = INSIGHT_ICONS[insight.type] || Lightbulb;
              const colorClass = INSIGHT_COLORS[insight.type] || INSIGHT_COLORS.recommendation;

              return (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className={`p-3 rounded-lg border ${colorClass}`}
                >
                  <div className="flex items-start gap-2">
                    <Icon className="w-4 h-4 mt-0.5 flex-shrink-0" />
                    <p className="text-sm">{insight.message}</p>
                  </div>
                </motion.div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default EngagementChart;

