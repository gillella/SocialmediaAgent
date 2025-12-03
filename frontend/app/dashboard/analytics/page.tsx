'use client';

import React, { useState } from 'react';
import { Header } from '@/components/dashboard/Header';
import {
  TrendingUp,
  TrendingDown,
  Eye,
  Heart,
  MessageCircle,
  Share2,
  Users,
  ArrowUpRight,
  ArrowDownRight,
  Calendar,
  ChevronDown,
} from 'lucide-react';

// Mock data for analytics
const overviewStats = [
  {
    label: 'Total Impressions',
    value: '2.4M',
    change: '+18.2%',
    positive: true,
    icon: Eye,
    color: 'primary',
  },
  {
    label: 'Total Engagements',
    value: '156.8K',
    change: '+12.5%',
    positive: true,
    icon: Heart,
    color: 'pink',
  },
  {
    label: 'New Followers',
    value: '+2,847',
    change: '+8.3%',
    positive: true,
    icon: Users,
    color: 'blue',
  },
  {
    label: 'Engagement Rate',
    value: '6.54%',
    change: '-0.8%',
    positive: false,
    icon: TrendingUp,
    color: 'green',
  },
];

const platformStats = [
  {
    id: 'twitter',
    name: 'X (Twitter)',
    color: '#1DA1F2',
    followers: '12.5K',
    impressions: '845K',
    engagements: '42.3K',
    engagementRate: '5.01%',
    trend: '+12%',
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    color: '#0077B5',
    followers: '8.2K',
    impressions: '1.2M',
    engagements: '89.4K',
    engagementRate: '7.45%',
    trend: '+23%',
  },
  {
    id: 'instagram',
    name: 'Instagram',
    color: '#E4405F',
    followers: '15.8K',
    impressions: '356K',
    engagements: '25.1K',
    engagementRate: '7.05%',
    trend: '+8%',
  },
];

const topPosts = [
  {
    id: 1,
    content: '🚀 Just launched our new AI-powered features! Check them out...',
    platform: 'linkedin',
    impressions: 125400,
    engagements: 8920,
    date: '2 days ago',
  },
  {
    id: 2,
    content: 'Thread: 10 tips for growing your social media presence in 2024 🧵',
    platform: 'twitter',
    impressions: 89200,
    engagements: 5640,
    date: '4 days ago',
  },
  {
    id: 3,
    content: 'Behind the scenes of our latest product shoot 📸',
    platform: 'instagram',
    impressions: 67800,
    engagements: 4210,
    date: '1 week ago',
  },
];

const timeRanges = ['Last 7 days', 'Last 30 days', 'Last 90 days', 'This year'];

export default function AnalyticsPage() {
  const [selectedRange, setSelectedRange] = useState('Last 30 days');

  return (
    <>
      <Header title="Analytics" />

      <div className="p-6 space-y-6">
        {/* Time Range Selector */}
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold">Performance Overview</h2>
            <p className="text-sm text-muted-foreground">
              Track your social media performance across all platforms
            </p>
          </div>
          <div className="relative">
            <button className="btn-secondary">
              <Calendar className="w-4 h-4" />
              {selectedRange}
              <ChevronDown className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Overview Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {overviewStats.map((stat) => (
            <div
              key={stat.label}
              className="bg-card border border-border rounded-xl p-5 hover:border-border/80 transition-colors"
            >
              <div className="flex items-start justify-between mb-3">
                <div
                  className={`p-2 rounded-lg ${
                    stat.color === 'primary'
                      ? 'bg-primary/10'
                      : stat.color === 'pink'
                      ? 'bg-pink-500/10'
                      : stat.color === 'blue'
                      ? 'bg-blue-500/10'
                      : 'bg-green-500/10'
                  }`}
                >
                  <stat.icon
                    className={`w-5 h-5 ${
                      stat.color === 'primary'
                        ? 'text-primary'
                        : stat.color === 'pink'
                        ? 'text-pink-500'
                        : stat.color === 'blue'
                        ? 'text-blue-500'
                        : 'text-green-500'
                    }`}
                  />
                </div>
                <div
                  className={`flex items-center gap-1 text-sm font-medium ${
                    stat.positive ? 'text-success' : 'text-destructive'
                  }`}
                >
                  {stat.positive ? (
                    <ArrowUpRight className="w-4 h-4" />
                  ) : (
                    <ArrowDownRight className="w-4 h-4" />
                  )}
                  {stat.change}
                </div>
              </div>
              <p className="text-2xl font-bold tracking-tight">{stat.value}</p>
              <p className="text-sm text-muted-foreground">{stat.label}</p>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Chart Placeholder */}
          <div className="lg:col-span-2 bg-card border border-border rounded-xl p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="font-semibold">Engagement Over Time</h3>
              <div className="flex items-center gap-4 text-sm">
                <span className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-full bg-primary" />
                  Impressions
                </span>
                <span className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-full bg-pink-500" />
                  Engagements
                </span>
              </div>
            </div>
            {/* Chart Area - Placeholder */}
            <div className="h-[300px] flex items-center justify-center bg-muted/30 rounded-lg border border-dashed border-border">
              <div className="text-center">
                <TrendingUp className="w-12 h-12 text-muted-foreground/50 mx-auto mb-2" />
                <p className="text-muted-foreground">
                  Chart visualization would go here
                </p>
                <p className="text-xs text-muted-foreground/70">
                  Integration with Recharts or Chart.js
                </p>
              </div>
            </div>
          </div>

          {/* Platform Breakdown */}
          <div className="bg-card border border-border rounded-xl p-6">
            <h3 className="font-semibold mb-4">Platform Breakdown</h3>
            <div className="space-y-4">
              {platformStats.map((platform) => (
                <div
                  key={platform.id}
                  className="p-4 rounded-lg bg-muted/30 border border-border"
                >
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <div
                        className="w-3 h-3 rounded-full"
                        style={{ backgroundColor: platform.color }}
                      />
                      <span className="font-medium text-sm">{platform.name}</span>
                    </div>
                    <span className="text-sm text-success font-medium">
                      {platform.trend}
                    </span>
                  </div>
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <p className="text-muted-foreground text-xs">Followers</p>
                      <p className="font-semibold">{platform.followers}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground text-xs">Impressions</p>
                      <p className="font-semibold">{platform.impressions}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground text-xs">Engagements</p>
                      <p className="font-semibold">{platform.engagements}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground text-xs">Eng. Rate</p>
                      <p className="font-semibold">{platform.engagementRate}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Top Performing Posts */}
        <div className="bg-card border border-border rounded-xl">
          <div className="flex items-center justify-between p-6 border-b border-border">
            <h3 className="font-semibold">Top Performing Posts</h3>
            <button className="text-sm text-primary hover:underline">
              View all posts
            </button>
          </div>
          <div className="divide-y divide-border">
            {topPosts.map((post, index) => (
              <div
                key={post.id}
                className="flex items-center gap-4 p-6 hover:bg-muted/30 transition-colors"
              >
                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-muted flex items-center justify-center font-bold text-sm">
                  {index + 1}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate">{post.content}</p>
                  <div className="flex items-center gap-3 mt-1 text-xs text-muted-foreground">
                    <span
                      className={`capitalize ${
                        post.platform === 'twitter'
                          ? 'text-[#1DA1F2]'
                          : post.platform === 'linkedin'
                          ? 'text-[#0077B5]'
                          : 'text-[#E4405F]'
                      }`}
                    >
                      {post.platform}
                    </span>
                    <span>•</span>
                    <span>{post.date}</span>
                  </div>
                </div>
                <div className="flex items-center gap-6 text-sm">
                  <div className="text-center">
                    <p className="font-semibold">
                      {(post.impressions / 1000).toFixed(1)}K
                    </p>
                    <p className="text-xs text-muted-foreground">Impressions</p>
                  </div>
                  <div className="text-center">
                    <p className="font-semibold">
                      {(post.engagements / 1000).toFixed(1)}K
                    </p>
                    <p className="text-xs text-muted-foreground">Engagements</p>
                  </div>
                  <div className="text-center">
                    <p className="font-semibold">
                      {((post.engagements / post.impressions) * 100).toFixed(1)}%
                    </p>
                    <p className="text-xs text-muted-foreground">Eng. Rate</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </>
  );
}

