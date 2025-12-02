"use client";

import React, { useState, useCallback } from "react";
import { motion } from "framer-motion";
import {
  Bold,
  Italic,
  Link,
  Image,
  Smile,
  Hash,
  Sparkles,
  Check,
  RefreshCw,
  Copy,
  Twitter,
  Linkedin,
  Instagram,
} from "lucide-react";

interface ContentEditorProps {
  initialContent?: string;
  platform?: string;
  maxLength?: number;
  suggestions?: {
    hashtags?: string[];
    emojis?: string[];
    toneAlternatives?: Array<{ tone: string; content: string }>;
  };
  allowMedia?: boolean;
  onAction?: (action: string, data: any) => void;
}

const PLATFORM_ICONS: Record<string, React.ElementType> = {
  twitter: Twitter,
  linkedin: Linkedin,
  instagram: Instagram,
};

const PLATFORM_COLORS: Record<string, string> = {
  twitter: "text-twitter border-twitter/20 bg-twitter/5",
  linkedin: "text-linkedin border-linkedin/20 bg-linkedin/5",
  instagram: "text-instagram border-instagram/20 bg-instagram/5",
};

export function ContentEditor({
  initialContent = "",
  platform = "linkedin",
  maxLength = 3000,
  suggestions,
  allowMedia = true,
  onAction,
}: ContentEditorProps) {
  const [content, setContent] = useState(initialContent);
  const [showSuggestions, setShowSuggestions] = useState(true);
  const [selectedTone, setSelectedTone] = useState<string | null>(null);

  const charCount = content.length;
  const charPercentage = (charCount / maxLength) * 100;
  const isOverLimit = charCount > maxLength;

  const PlatformIcon = PLATFORM_ICONS[platform] || Linkedin;
  const platformColor = PLATFORM_COLORS[platform] || PLATFORM_COLORS.linkedin;

  const handleContentChange = useCallback(
    (e: React.ChangeEvent<HTMLTextAreaElement>) => {
      setContent(e.target.value);
    },
    []
  );

  const handleAddHashtag = useCallback((hashtag: string) => {
    setContent((prev) => `${prev}\n${hashtag}`);
  }, []);

  const handleToneSwitch = useCallback((tone: string, newContent: string) => {
    setSelectedTone(tone);
    setContent(newContent);
  }, []);

  const handleApprove = useCallback(() => {
    onAction?.("approve", { content, platform });
  }, [content, platform, onAction]);

  const handleRegenerate = useCallback(() => {
    onAction?.("regenerate", { platform });
  }, [platform, onAction]);

  const handleCopy = useCallback(() => {
    navigator.clipboard.writeText(content);
  }, [content]);

  return (
    <div className="rounded-xl border bg-card overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b bg-muted/30">
        <div className="flex items-center gap-2">
          <div className={`p-1.5 rounded-lg border ${platformColor}`}>
            <PlatformIcon className="w-4 h-4" />
          </div>
          <span className="font-medium text-sm capitalize">{platform} Post</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleCopy}
            className="p-2 rounded-lg hover:bg-muted transition-colors"
            title="Copy to clipboard"
          >
            <Copy className="w-4 h-4 text-muted-foreground" />
          </button>
          <button
            onClick={handleRegenerate}
            className="p-2 rounded-lg hover:bg-muted transition-colors"
            title="Regenerate content"
          >
            <RefreshCw className="w-4 h-4 text-muted-foreground" />
          </button>
        </div>
      </div>

      {/* Editor */}
      <div className="p-4">
        <textarea
          value={content}
          onChange={handleContentChange}
          placeholder="Write your post..."
          className="w-full min-h-[200px] resize-none bg-transparent text-foreground placeholder:text-muted-foreground focus:outline-none"
        />

        {/* Character count */}
        <div className="flex items-center justify-between mt-4 pt-4 border-t">
          <div className="flex items-center gap-3">
            {/* Toolbar */}
            <button className="p-2 rounded-lg hover:bg-muted transition-colors">
              <Bold className="w-4 h-4 text-muted-foreground" />
            </button>
            <button className="p-2 rounded-lg hover:bg-muted transition-colors">
              <Italic className="w-4 h-4 text-muted-foreground" />
            </button>
            <button className="p-2 rounded-lg hover:bg-muted transition-colors">
              <Link className="w-4 h-4 text-muted-foreground" />
            </button>
            {allowMedia && (
              <button className="p-2 rounded-lg hover:bg-muted transition-colors">
                <Image className="w-4 h-4 text-muted-foreground" />
              </button>
            )}
            <button className="p-2 rounded-lg hover:bg-muted transition-colors">
              <Smile className="w-4 h-4 text-muted-foreground" />
            </button>
          </div>

          <div className="flex items-center gap-2">
            <div
              className={`text-sm ${
                isOverLimit ? "text-destructive" : "text-muted-foreground"
              }`}
            >
              {charCount}/{maxLength}
            </div>
            <div className="w-20 h-2 rounded-full bg-muted overflow-hidden">
              <motion.div
                className={`h-full rounded-full ${
                  isOverLimit
                    ? "bg-destructive"
                    : charPercentage > 80
                    ? "bg-amber-500"
                    : "bg-primary"
                }`}
                initial={{ width: 0 }}
                animate={{ width: `${Math.min(charPercentage, 100)}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Suggestions Panel */}
      {showSuggestions && suggestions && (
        <div className="border-t bg-muted/20 p-4">
          {/* Hashtag suggestions */}
          {suggestions.hashtags && suggestions.hashtags.length > 0 && (
            <div className="mb-4">
              <div className="flex items-center gap-2 mb-2">
                <Hash className="w-4 h-4 text-primary" />
                <span className="text-sm font-medium">Suggested Hashtags</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {suggestions.hashtags.map((hashtag) => (
                  <button
                    key={hashtag}
                    onClick={() => handleAddHashtag(hashtag)}
                    className="px-3 py-1 rounded-full text-sm bg-primary/10 text-primary hover:bg-primary/20 transition-colors"
                  >
                    {hashtag}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Tone alternatives */}
          {suggestions.toneAlternatives &&
            suggestions.toneAlternatives.length > 0 && (
              <div>
                <div className="flex items-center gap-2 mb-2">
                  <Sparkles className="w-4 h-4 text-primary" />
                  <span className="text-sm font-medium">Tone Variations</span>
                </div>
                <div className="flex flex-wrap gap-2">
                  {suggestions.toneAlternatives.map((alt) => (
                    <button
                      key={alt.tone}
                      onClick={() => handleToneSwitch(alt.tone, alt.content)}
                      className={`px-3 py-1.5 rounded-lg text-sm border transition-colors ${
                        selectedTone === alt.tone
                          ? "bg-primary text-primary-foreground border-primary"
                          : "bg-card hover:bg-muted border-border"
                      }`}
                    >
                      {alt.tone}
                    </button>
                  ))}
                </div>
              </div>
            )}
        </div>
      )}

      {/* Action buttons */}
      <div className="flex items-center justify-end gap-3 px-4 py-3 border-t bg-muted/30">
        <button
          onClick={handleRegenerate}
          className="px-4 py-2 rounded-lg border bg-card hover:bg-muted transition-colors text-sm font-medium"
        >
          Regenerate
        </button>
        <button
          onClick={handleApprove}
          disabled={isOverLimit}
          className="px-4 py-2 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm font-medium flex items-center gap-2"
        >
          <Check className="w-4 h-4" />
          Approve Content
        </button>
      </div>
    </div>
  );
}

export default ContentEditor;

