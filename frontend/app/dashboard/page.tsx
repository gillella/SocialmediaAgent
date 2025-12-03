'use client';

import React from 'react';
import { Header } from '@/components/dashboard/Header';
import { PlatformStatus } from '@/components/dashboard/PlatformStatus';
import {
  TrendingUp,
  Users,
  Eye,
  Heart,
  MessageCircle,
  Share2,
  ArrowUpRight,
  ArrowDownRight,
  Calendar,
  PenSquare,
  Sparkles,
} from 'lucide-react';
import Link from 'next/link';

// Quick Stats Data
const quickStats = [
  {
    label: 'Total Reach',
    value: '124.5K',
    change: '+12.3%',
    positive: true,
    icon: Eye,
  },
  {
    label: 'Engagements',
    value: '8,432',
    change: '+8.1%',
    positive: true,
    icon: Heart,
  },
  {
    label: 'Followers',
    value: '15.2K',
    change: '+234',
    positive: true,
    icon: Users,
  },
  {
    label: 'Scheduled',
    value: '12',
    change: 'posts',
    positive: true,
    icon: Calendar,
  },
];

// Recent Posts Data
const recentPosts = [
  {
    id: 1,
    content: 'Excited to announce our new AI-powered features! 🚀',
    platform: 'twitter',
    status: 'published',
    engagement: { likes: 234, comments: 45, shares: 12 },
    publishedAt: '2 hours ago',
  },
  {
    id: 2,
    content: 'Behind the scenes of our latest product development...',
    platform: 'linkedin',
    status: 'published',
    engagement: { likes: 156, comments: 23, shares: 8 },
    publishedAt: '5 hours ago',
  },
  {
    id: 3,
    content: 'Check out our new feature release! Link in bio 📱',
    platform: 'instagram',
    status: 'scheduled',
    engagement: { likes: 0, comments: 0, shares: 0 },
    publishedAt: 'Tomorrow, 9:00 AM',
  },
];

const platformColors: Record<string, string> = {
  twitter: 'text-[#1DA1F2] bg-[#1DA1F2]/10',
  linkedin: 'text-[#0077B5] bg-[#0077B5]/10',
  instagram: 'text-[#E4405F] bg-[#E4405F]/10',
  facebook: 'text-[#1877F2] bg-[#1877F2]/10',
};

export default function DashboardPage() {
  return (
    <>
      <Header title="Dashboard" />

      <div className="p-6 space-y-6">
        {/* Welcome Banner */}
        <div className="relative overflow-hidden rounded-2xl gradient-mesh bg-card border border-border p-6">
          <div className="relative z-10">
            <h2 className="text-2xl font-bold mb-2">
              Welcome back! 👋
            </h2>
            <p className="text-muted-foreground mb-4 max-w-lg">
              Your social media presence is growing. Here's what's happening across your platforms today.
            </p>
            <div className="flex gap-3">
              <Link href="/dashboard/compose" className="btn-primary">
                <PenSquare className="w-4 h-4" />
                Create Post
              </Link>
              <Link href="/dashboard/chat" className="btn-secondary">
                <Sparkles className="w-4 h-4" />
                AI Assistant
              </Link>
            </div>
          </div>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {quickStats.map((stat) => (
            <div
              key={stat.label}
              className="bg-card border border-border rounded-xl p-5 hover:border-border/80 transition-colors"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="p-2 rounded-lg bg-primary/10">
                  <stat.icon className="w-5 h-5 text-primary" />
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
          {/* Recent Posts */}
          <div className="lg:col-span-2 bg-card border border-border rounded-xl">
            <div className="flex items-center justify-between p-5 border-b border-border">
              <h3 className="font-semibold">Recent Posts</h3>
              <Link
                href="/dashboard/calendar"
                className="text-sm text-primary hover:underline"
              >
                View all
              </Link>
            </div>
            <div className="divide-y divide-border">
              {recentPosts.map((post) => (
                <div
                  key={post.id}
                  className="p-5 hover:bg-muted/30 transition-colors"
                >
                  <div className="flex items-start gap-4">
                    {/* Platform Badge */}
                    <div
                      className={`p-2 rounded-lg ${
                        platformColors[post.platform]
                      }`}
                    >
                      {post.platform === 'twitter' && (
                        <svg viewBox="0 0 24 24" className="w-5 h-5 fill-current">
                          <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
                        </svg>
                      )}
                      {post.platform === 'linkedin' && (
                        <svg viewBox="0 0 24 24" className="w-5 h-5 fill-current">
                          <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z" />
                        </svg>
                      )}
                      {post.platform === 'instagram' && (
                        <svg viewBox="0 0 24 24" className="w-5 h-5 fill-current">
                          <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z" />
                        </svg>
                      )}
                    </div>

                    {/* Content */}
                    <div className="flex-1 min-w-0">
                      <p className="text-sm mb-2 line-clamp-2">{post.content}</p>
                      <div className="flex items-center gap-4 text-muted-foreground">
                        <span className="text-xs">{post.publishedAt}</span>
                        {post.status === 'published' && (
                          <div className="flex items-center gap-3 text-xs">
                            <span className="flex items-center gap-1">
                              <Heart className="w-3.5 h-3.5" />
                              {post.engagement.likes}
                            </span>
                            <span className="flex items-center gap-1">
                              <MessageCircle className="w-3.5 h-3.5" />
                              {post.engagement.comments}
                            </span>
                            <span className="flex items-center gap-1">
                              <Share2 className="w-3.5 h-3.5" />
                              {post.engagement.shares}
                            </span>
                          </div>
                        )}
                        {post.status === 'scheduled' && (
                          <span className="badge badge-warning text-xs">
                            Scheduled
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Platform Status */}
          <div className="space-y-6">
            <PlatformStatus />

            {/* Quick Actions */}
            <div className="bg-card border border-border rounded-xl p-4">
              <h3 className="font-semibold mb-4">Quick Actions</h3>
              <div className="space-y-2">
                <Link
                  href="/dashboard/compose"
                  className="flex items-center gap-3 p-3 rounded-lg hover:bg-muted transition-colors"
                >
                  <div className="p-2 rounded-lg bg-primary/10">
                    <PenSquare className="w-4 h-4 text-primary" />
                  </div>
                  <div>
                    <p className="font-medium text-sm">Create Post</p>
                    <p className="text-xs text-muted-foreground">
                      Write and schedule content
                    </p>
                  </div>
                </Link>
                <Link
                  href="/dashboard/analytics"
                  className="flex items-center gap-3 p-3 rounded-lg hover:bg-muted transition-colors"
                >
                  <div className="p-2 rounded-lg bg-success/10">
                    <TrendingUp className="w-4 h-4 text-success" />
                  </div>
                  <div>
                    <p className="font-medium text-sm">View Analytics</p>
                    <p className="text-xs text-muted-foreground">
                      Track your performance
                    </p>
                  </div>
                </Link>
                <Link
                  href="/dashboard/calendar"
                  className="flex items-center gap-3 p-3 rounded-lg hover:bg-muted transition-colors"
                >
                  <div className="p-2 rounded-lg bg-warning/10">
                    <Calendar className="w-4 h-4 text-warning" />
                  </div>
                  <div>
                    <p className="font-medium text-sm">Content Calendar</p>
                    <p className="text-xs text-muted-foreground">
                      Plan your content
                    </p>
                  </div>
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

