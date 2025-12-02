"use client";

import React from "react";
import { motion } from "framer-motion";
import {
  Heart,
  MessageCircle,
  Repeat2,
  Share,
  MoreHorizontal,
  Twitter,
  Linkedin,
  Instagram,
} from "lucide-react";

interface PostPreviewProps {
  content: string;
  platform?: string;
  media?: string[];
  author?: {
    name: string;
    avatar: string;
    handle: string;
  };
  scheduledTime?: string;
  variant?: "card" | "feed" | "minimal";
  onAction?: (action: string, data: any) => void;
}

const DEFAULT_AUTHOR = {
  name: "Your Profile",
  avatar: "",
  handle: "@yourhandle",
};

const PLATFORM_STYLES: Record<string, { bg: string; accent: string; icon: React.ElementType }> = {
  twitter: { bg: "bg-[#15202b]", accent: "text-twitter", icon: Twitter },
  linkedin: { bg: "bg-white", accent: "text-linkedin", icon: Linkedin },
  instagram: { bg: "bg-white", accent: "text-instagram", icon: Instagram },
};

export function PostPreview({
  content,
  platform = "linkedin",
  media,
  author = DEFAULT_AUTHOR,
  scheduledTime,
  variant = "card",
}: PostPreviewProps) {
  const style = PLATFORM_STYLES[platform] || PLATFORM_STYLES.linkedin;
  const PlatformIcon = style.icon;
  const isTwitter = platform === "twitter";

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      className="rounded-xl border overflow-hidden"
    >
      {/* Preview header */}
      <div className="flex items-center justify-between px-4 py-2 bg-muted/30 border-b">
        <div className="flex items-center gap-2">
          <PlatformIcon className={`w-4 h-4 ${style.accent}`} />
          <span className="text-sm text-muted-foreground">Preview</span>
        </div>
        {scheduledTime && (
          <span className="text-xs text-muted-foreground">
            Scheduled: {new Date(scheduledTime).toLocaleString()}
          </span>
        )}
      </div>

      {/* Post preview */}
      <div
        className={`p-4 ${
          isTwitter ? "bg-[#15202b] text-white" : "bg-white text-slate-900"
        }`}
      >
        {/* Author info */}
        <div className="flex items-start gap-3">
          <div className="w-12 h-12 rounded-full bg-gradient-to-br from-primary to-purple-600 flex items-center justify-center text-white font-bold">
            {author.name.charAt(0)}
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <span className="font-bold truncate">{author.name}</span>
              {platform === "twitter" && (
                <span className="text-blue-400">✓</span>
              )}
            </div>
            <span
              className={`text-sm ${
                isTwitter ? "text-slate-400" : "text-slate-500"
              }`}
            >
              {author.handle}
            </span>
          </div>
          <button className="p-2 rounded-full hover:bg-white/10 transition-colors">
            <MoreHorizontal className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="mt-3 whitespace-pre-wrap text-[15px] leading-relaxed">
          {content}
        </div>

        {/* Media */}
        {media && media.length > 0 && (
          <div className="mt-3 rounded-xl overflow-hidden border border-slate-200 dark:border-slate-700">
            <div className="aspect-video bg-muted flex items-center justify-center">
              <span className="text-muted-foreground">Media Preview</span>
            </div>
          </div>
        )}

        {/* Engagement preview */}
        <div
          className={`flex items-center justify-between mt-4 pt-4 border-t ${
            isTwitter ? "border-slate-700" : "border-slate-200"
          }`}
        >
          <button
            className={`flex items-center gap-2 p-2 rounded-full hover:bg-pink-500/10 transition-colors ${
              isTwitter ? "hover:text-pink-500" : "hover:text-pink-600"
            }`}
          >
            <Heart className="w-5 h-5" />
            <span className="text-sm">0</span>
          </button>
          <button
            className={`flex items-center gap-2 p-2 rounded-full hover:bg-blue-500/10 transition-colors ${
              isTwitter ? "hover:text-blue-400" : "hover:text-blue-600"
            }`}
          >
            <MessageCircle className="w-5 h-5" />
            <span className="text-sm">0</span>
          </button>
          <button
            className={`flex items-center gap-2 p-2 rounded-full hover:bg-green-500/10 transition-colors ${
              isTwitter ? "hover:text-green-400" : "hover:text-green-600"
            }`}
          >
            <Repeat2 className="w-5 h-5" />
            <span className="text-sm">0</span>
          </button>
          <button
            className={`flex items-center gap-2 p-2 rounded-full hover:bg-blue-500/10 transition-colors ${
              isTwitter ? "hover:text-blue-400" : "hover:text-blue-600"
            }`}
          >
            <Share className="w-5 h-5" />
          </button>
        </div>
      </div>
    </motion.div>
  );
}

export default PostPreview;

