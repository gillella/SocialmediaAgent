'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  PenSquare,
  Calendar,
  BarChart3,
  Inbox,
  Settings,
  Sparkles,
  ChevronLeft,
  ChevronRight,
  Home,
  Zap,
  Users,
  HelpCircle,
} from 'lucide-react';

interface NavItem {
  name: string;
  href: string;
  icon: React.ReactNode;
  badge?: string;
}

const mainNavItems: NavItem[] = [
  {
    name: 'Dashboard',
    href: '/dashboard',
    icon: <Home className="w-5 h-5" />,
  },
  {
    name: 'Compose',
    href: '/dashboard/compose',
    icon: <PenSquare className="w-5 h-5" />,
  },
  {
    name: 'Calendar',
    href: '/dashboard/calendar',
    icon: <Calendar className="w-5 h-5" />,
  },
  {
    name: 'Analytics',
    href: '/dashboard/analytics',
    icon: <BarChart3 className="w-5 h-5" />,
  },
  {
    name: 'Inbox',
    href: '/dashboard/inbox',
    icon: <Inbox className="w-5 h-5" />,
    badge: '12',
  },
];

const secondaryNavItems: NavItem[] = [
  {
    name: 'Automations',
    href: '/dashboard/automations',
    icon: <Zap className="w-5 h-5" />,
  },
  {
    name: 'Team',
    href: '/dashboard/team',
    icon: <Users className="w-5 h-5" />,
  },
  {
    name: 'Settings',
    href: '/dashboard/settings',
    icon: <Settings className="w-5 h-5" />,
  },
];

export function Sidebar() {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);

  const isActive = (href: string) => {
    if (href === '/dashboard') {
      return pathname === href;
    }
    return pathname.startsWith(href);
  };

  return (
    <aside
      className={`
        fixed left-0 top-0 h-screen bg-card border-r border-border
        flex flex-col transition-all duration-300 z-40
        ${collapsed ? 'w-[72px]' : 'w-[280px]'}
      `}
    >
      {/* Logo */}
      <div className="flex items-center justify-between h-16 px-4 border-b border-border">
        <Link href="/dashboard" className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl gradient-primary flex items-center justify-center">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          {!collapsed && (
            <span className="font-bold text-lg tracking-tight">
              AI<span className="gradient-text">SMM</span>
            </span>
          )}
        </Link>
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="p-1.5 rounded-lg hover:bg-muted transition-colors text-muted-foreground hover:text-foreground"
        >
          {collapsed ? (
            <ChevronRight className="w-4 h-4" />
          ) : (
            <ChevronLeft className="w-4 h-4" />
          )}
        </button>
      </div>

      {/* Main Navigation */}
      <nav className="flex-1 py-4 overflow-y-auto">
        <div className="space-y-1 px-2">
          {mainNavItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`
                flex items-center gap-3 px-3 py-2.5 rounded-lg
                font-medium transition-all duration-200
                ${
                  isActive(item.href)
                    ? 'bg-primary/10 text-primary'
                    : 'text-muted-foreground hover:bg-muted hover:text-foreground'
                }
              `}
            >
              <span className="flex-shrink-0">{item.icon}</span>
              {!collapsed && (
                <>
                  <span className="flex-1">{item.name}</span>
                  {item.badge && (
                    <span className="px-2 py-0.5 text-xs font-semibold bg-primary/15 text-primary rounded-full">
                      {item.badge}
                    </span>
                  )}
                </>
              )}
            </Link>
          ))}
        </div>

        {/* Divider */}
        <div className="my-4 mx-4 border-t border-border" />

        {/* Secondary Navigation */}
        <div className="space-y-1 px-2">
          {!collapsed && (
            <span className="px-3 text-xs font-semibold text-muted-foreground uppercase tracking-wider">
              Settings
            </span>
          )}
          {secondaryNavItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`
                flex items-center gap-3 px-3 py-2.5 rounded-lg
                font-medium transition-all duration-200
                ${
                  isActive(item.href)
                    ? 'bg-primary/10 text-primary'
                    : 'text-muted-foreground hover:bg-muted hover:text-foreground'
                }
              `}
            >
              <span className="flex-shrink-0">{item.icon}</span>
              {!collapsed && <span>{item.name}</span>}
            </Link>
          ))}
        </div>
      </nav>

      {/* AI Assistant CTA */}
      {!collapsed && (
        <div className="p-4">
          <div className="p-4 rounded-xl bg-gradient-to-br from-primary/10 to-primary/5 border border-primary/20">
            <div className="flex items-center gap-2 mb-2">
              <Sparkles className="w-4 h-4 text-primary" />
              <span className="font-semibold text-sm">AI Assistant</span>
            </div>
            <p className="text-xs text-muted-foreground mb-3">
              Get help creating content, scheduling, and more.
            </p>
            <Link
              href="/dashboard/chat"
              className="btn-primary w-full text-sm py-2"
            >
              Start Chat
            </Link>
          </div>
        </div>
      )}

      {/* Help */}
      <div className="p-2 border-t border-border">
        <button className="flex items-center gap-3 w-full px-3 py-2.5 rounded-lg text-muted-foreground hover:bg-muted hover:text-foreground transition-colors">
          <HelpCircle className="w-5 h-5" />
          {!collapsed && <span className="font-medium">Help & Support</span>}
        </button>
      </div>
    </aside>
  );
}

