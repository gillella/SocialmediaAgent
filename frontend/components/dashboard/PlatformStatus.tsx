'use client';

import React from 'react';
import { Check, AlertCircle, Loader2, Plus } from 'lucide-react';

interface Platform {
  id: string;
  name: string;
  icon: React.ReactNode;
  connected: boolean;
  username?: string;
  status: 'connected' | 'disconnected' | 'error' | 'loading';
}

// Platform Icons as SVG components
const TwitterIcon = () => (
  <svg viewBox="0 0 24 24" className="w-5 h-5 fill-current">
    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
  </svg>
);

const LinkedInIcon = () => (
  <svg viewBox="0 0 24 24" className="w-5 h-5 fill-current">
    <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z" />
  </svg>
);

const InstagramIcon = () => (
  <svg viewBox="0 0 24 24" className="w-5 h-5 fill-current">
    <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z" />
  </svg>
);

const FacebookIcon = () => (
  <svg viewBox="0 0 24 24" className="w-5 h-5 fill-current">
    <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z" />
  </svg>
);

const platforms: Platform[] = [
  {
    id: 'twitter',
    name: 'X (Twitter)',
    icon: <TwitterIcon />,
    connected: true,
    username: '@aismm_demo',
    status: 'connected',
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    icon: <LinkedInIcon />,
    connected: true,
    username: 'AISMM Demo',
    status: 'connected',
  },
  {
    id: 'instagram',
    name: 'Instagram',
    icon: <InstagramIcon />,
    connected: false,
    status: 'disconnected',
  },
  {
    id: 'facebook',
    name: 'Facebook',
    icon: <FacebookIcon />,
    connected: false,
    status: 'disconnected',
  },
];

export function PlatformStatus() {
  return (
    <div className="bg-card border border-border rounded-xl p-4">
      <h3 className="font-semibold mb-4">Connected Accounts</h3>
      <div className="space-y-3">
        {platforms.map((platform) => (
          <div
            key={platform.id}
            className={`
              flex items-center gap-3 p-3 rounded-lg border transition-all duration-200
              ${
                platform.connected
                  ? 'bg-muted/30 border-border'
                  : 'border-dashed border-muted-foreground/30 hover:border-muted-foreground/50'
              }
            `}
          >
            {/* Platform Icon */}
            <div
              className={`
                p-2 rounded-lg
                ${
                  platform.id === 'twitter'
                    ? 'bg-[#1DA1F2]/10 text-[#1DA1F2]'
                    : platform.id === 'linkedin'
                    ? 'bg-[#0077B5]/10 text-[#0077B5]'
                    : platform.id === 'instagram'
                    ? 'bg-[#E4405F]/10 text-[#E4405F]'
                    : 'bg-[#1877F2]/10 text-[#1877F2]'
                }
              `}
            >
              {platform.icon}
            </div>

            {/* Platform Info */}
            <div className="flex-1 min-w-0">
              <p className="font-medium text-sm">{platform.name}</p>
              {platform.connected && platform.username && (
                <p className="text-xs text-muted-foreground truncate">
                  {platform.username}
                </p>
              )}
            </div>

            {/* Status */}
            <div className="flex-shrink-0">
              {platform.status === 'connected' && (
                <div className="flex items-center gap-1.5 text-success">
                  <Check className="w-4 h-4" />
                </div>
              )}
              {platform.status === 'disconnected' && (
                <button className="btn-ghost text-xs py-1 px-2">
                  <Plus className="w-3 h-3" />
                  Connect
                </button>
              )}
              {platform.status === 'error' && (
                <div className="flex items-center gap-1.5 text-destructive">
                  <AlertCircle className="w-4 h-4" />
                </div>
              )}
              {platform.status === 'loading' && (
                <Loader2 className="w-4 h-4 animate-spin text-muted-foreground" />
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

