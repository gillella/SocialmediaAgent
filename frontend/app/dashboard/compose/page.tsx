'use client';

import React, { useState } from 'react';
import { Header } from '@/components/dashboard/Header';
import {
  Image,
  Video,
  Smile,
  Hash,
  AtSign,
  Link2,
  Calendar,
  Sparkles,
  Send,
  ChevronDown,
  Loader2,
  Check,
  Clock,
  Globe,
} from 'lucide-react';
import {
  TwitterPreview,
  LinkedInPreview,
  InstagramPreview,
  FacebookPreview,
} from '@/components/compose/PostPreviewCards';

// Platform Icons
const TwitterIcon = () => (
  <svg viewBox="0 0 24 24" className="w-4 h-4 fill-current">
    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
  </svg>
);

const LinkedInIcon = () => (
  <svg viewBox="0 0 24 24" className="w-4 h-4 fill-current">
    <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z" />
  </svg>
);

const InstagramIcon = () => (
  <svg viewBox="0 0 24 24" className="w-4 h-4 fill-current">
    <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z" />
  </svg>
);

const FacebookIcon = () => (
  <svg viewBox="0 0 24 24" className="w-4 h-4 fill-current">
    <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z" />
  </svg>
);

interface Platform {
  id: string;
  name: string;
  icon: React.ReactNode;
  maxLength: number;
  color: string;
  enabled: boolean;
}

const platforms: Platform[] = [
  { id: 'twitter', name: 'X (Twitter)', icon: <TwitterIcon />, maxLength: 280, color: '#1DA1F2', enabled: true },
  { id: 'linkedin', name: 'LinkedIn', icon: <LinkedInIcon />, maxLength: 3000, color: '#0077B5', enabled: true },
  { id: 'instagram', name: 'Instagram', icon: <InstagramIcon />, maxLength: 2200, color: '#E4405F', enabled: false },
  { id: 'facebook', name: 'Facebook', icon: <FacebookIcon />, maxLength: 63206, color: '#1877F2', enabled: false },
];

export default function ComposePage() {
  const [content, setContent] = useState('');
  const [selectedPlatforms, setSelectedPlatforms] = useState<string[]>(['twitter', 'linkedin']);
  const [isAIGenerating, setIsAIGenerating] = useState(false);
  const [activePreview, setActivePreview] = useState<string>('twitter');

  const togglePlatform = (platformId: string) => {
    setSelectedPlatforms((prev) =>
      prev.includes(platformId)
        ? prev.filter((p) => p !== platformId)
        : [...prev, platformId]
    );
  };

  const getMinMaxLength = () => {
    const selectedPlatformData = platforms.filter((p) => selectedPlatforms.includes(p.id));
    if (selectedPlatformData.length === 0) return 280;
    return Math.min(...selectedPlatformData.map((p) => p.maxLength));
  };

  const getCharacterStatus = () => {
    const count = content.length;
    const max = getMinMaxLength();
    if (count > max) return 'danger';
    if (count > max * 0.9) return 'warning';
    return 'normal';
  };

  const handleAIGenerate = async () => {
    setIsAIGenerating(true);
    setTimeout(() => {
      setContent(
        "🚀 Exciting news! We've just launched our AI-powered social media manager. Create, schedule, and analyze your content with ease.\n\n✨ Key features:\n• Smart content suggestions\n• Multi-platform posting\n• Real-time analytics\n\n#AI #SocialMedia #Innovation"
      );
      setIsAIGenerating(false);
    }, 2000);
  };

  const renderPreview = () => {
    switch (activePreview) {
      case 'twitter':
        return <TwitterPreview platform="twitter" content={content} />;
      case 'linkedin':
        return <LinkedInPreview platform="linkedin" content={content} />;
      case 'instagram':
        return <InstagramPreview platform="instagram" content={content} />;
      case 'facebook':
        return <FacebookPreview platform="facebook" content={content} />;
      default:
        return <TwitterPreview platform="twitter" content={content} />;
    }
  };

  return (
    <>
      <Header title="Create Post" />

      <div className="p-6">
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          {/* Composer - Left Side */}
          <div className="lg:col-span-3">
            <div className="bg-card border border-border rounded-2xl overflow-hidden">
              {/* Platform Selector */}
              <div className="flex items-center justify-between p-4 border-b border-border">
                <span className="font-semibold">Select Platforms</span>
                <div className="flex items-center gap-1 p-1 bg-muted rounded-lg">
                  {platforms.map((platform) => (
                    <button
                      key={platform.id}
                      onClick={() => platform.enabled && togglePlatform(platform.id)}
                      disabled={!platform.enabled}
                      className={`
                        relative p-2.5 rounded-md transition-all duration-200
                        ${selectedPlatforms.includes(platform.id) ? 'bg-background shadow-sm' : 'hover:bg-background/50'}
                        ${!platform.enabled && 'opacity-40 cursor-not-allowed'}
                      `}
                      style={{ color: selectedPlatforms.includes(platform.id) ? platform.color : undefined }}
                      title={platform.name}
                    >
                      {platform.icon}
                      {selectedPlatforms.includes(platform.id) && (
                        <span
                          className="absolute -top-1 -right-1 w-3 h-3 rounded-full flex items-center justify-center"
                          style={{ backgroundColor: platform.color }}
                        >
                          <Check className="w-2 h-2 text-white" />
                        </span>
                      )}
                    </button>
                  ))}
                </div>
              </div>

              {/* Content Area */}
              <div className="p-6">
                <textarea
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  placeholder="What's on your mind? Start typing or use AI to generate content..."
                  className="w-full min-h-[200px] text-lg bg-transparent border-0 resize-none focus:outline-none focus:ring-0 placeholder:text-muted-foreground"
                />

                {/* AI Suggestion Box */}
                {content.length === 0 && (
                  <div className="mt-4 p-4 rounded-xl bg-gradient-to-br from-primary/5 to-primary/10 border border-primary/20">
                    <div className="flex items-start gap-3">
                      <div className="p-2 rounded-lg bg-primary/10">
                        <Sparkles className="w-5 h-5 text-primary" />
                      </div>
                      <div className="flex-1">
                        <p className="font-medium text-sm mb-1">AI Content Assistant</p>
                        <p className="text-sm text-muted-foreground mb-3">
                          Let AI help you create engaging content tailored for your audience.
                        </p>
                        <button
                          onClick={handleAIGenerate}
                          disabled={isAIGenerating}
                          className="btn-primary text-sm py-2"
                        >
                          {isAIGenerating ? (
                            <>
                              <Loader2 className="w-4 h-4 animate-spin" />
                              Generating...
                            </>
                          ) : (
                            <>
                              <Sparkles className="w-4 h-4" />
                              Generate with AI
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  </div>
                )}
              </div>

              {/* Toolbar */}
              <div className="px-6 py-3 border-t border-border">
                <div className="flex items-center gap-1">
                  <button className="btn-icon" title="Add image">
                    <Image className="w-5 h-5" />
                  </button>
                  <button className="btn-icon" title="Add video">
                    <Video className="w-5 h-5" />
                  </button>
                  <button className="btn-icon" title="Add emoji">
                    <Smile className="w-5 h-5" />
                  </button>
                  <button className="btn-icon" title="Add hashtag">
                    <Hash className="w-5 h-5" />
                  </button>
                  <button className="btn-icon" title="Mention">
                    <AtSign className="w-5 h-5" />
                  </button>
                  <button className="btn-icon" title="Add link">
                    <Link2 className="w-5 h-5" />
                  </button>
                  <div className="flex-1" />
                  <button
                    onClick={handleAIGenerate}
                    disabled={isAIGenerating}
                    className="btn-ghost text-primary text-sm"
                  >
                    {isAIGenerating ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      <Sparkles className="w-4 h-4" />
                    )}
                    Enhance with AI
                  </button>
                </div>
              </div>

              {/* Footer */}
              <div className="flex items-center justify-between px-6 py-4 border-t border-border bg-muted/30">
                <div className="flex items-center gap-4">
                  <div
                    className={`
                      text-sm font-medium tabular-nums
                      ${getCharacterStatus() === 'warning' && 'text-warning'}
                      ${getCharacterStatus() === 'danger' && 'text-destructive'}
                    `}
                  >
                    {content.length} / {getMinMaxLength()}
                  </div>
                  <span className="text-sm text-muted-foreground">
                    Posting to {selectedPlatforms.length} platform{selectedPlatforms.length !== 1 && 's'}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <button className="btn-secondary">
                    <Clock className="w-4 h-4" />
                    Schedule
                    <ChevronDown className="w-4 h-4" />
                  </button>
                  <button
                    className="btn-primary"
                    disabled={content.length === 0 || selectedPlatforms.length === 0}
                  >
                    <Send className="w-4 h-4" />
                    Post Now
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Preview - Right Side */}
          <div className="lg:col-span-2">
            <div className="sticky top-24">
              <div className="bg-card border border-border rounded-2xl overflow-hidden">
                {/* Preview Header */}
                <div className="flex items-center justify-between p-4 border-b border-border">
                  <span className="font-semibold text-sm">Live Preview</span>
                  <div className="flex items-center gap-1 p-1 bg-muted rounded-lg">
                    {selectedPlatforms.map((platformId) => {
                      const platform = platforms.find((p) => p.id === platformId);
                      if (!platform) return null;
                      return (
                        <button
                          key={platformId}
                          onClick={() => setActivePreview(platformId)}
                          className={`
                            p-2 rounded-md transition-all duration-200
                            ${activePreview === platformId ? 'bg-background shadow-sm' : 'hover:bg-background/50'}
                          `}
                          style={{ color: activePreview === platformId ? platform.color : undefined }}
                        >
                          {platform.icon}
                        </button>
                      );
                    })}
                  </div>
                </div>

                {/* Preview Content */}
                <div className="p-4">
                  {renderPreview()}
                </div>

                {/* Preview Info */}
                <div className="px-4 pb-4">
                  <div className="flex items-center gap-2 text-xs text-muted-foreground">
                    <Globe className="w-3.5 h-3.5" />
                    <span>Preview may differ slightly from actual post</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

