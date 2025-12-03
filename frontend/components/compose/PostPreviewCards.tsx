'use client';

import React from 'react';
import { Heart, MessageCircle, Share2, Bookmark, MoreHorizontal } from 'lucide-react';

interface PostPreviewProps {
  platform: string;
  content: string;
  username?: string;
  avatar?: string;
}

// Twitter Preview
export function TwitterPreview({ content, username = '@aismm_demo' }: PostPreviewProps) {
  return (
    <div className="preview-card bg-black text-white">
      <div className="p-4">
        <div className="flex items-start gap-3">
          {/* Avatar */}
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary to-purple-600 flex-shrink-0" />
          
          <div className="flex-1 min-w-0">
            {/* Header */}
            <div className="flex items-center gap-2 mb-1">
              <span className="font-bold text-sm">AISMM Demo</span>
              <span className="text-gray-500 text-sm">{username}</span>
              <span className="text-gray-500 text-sm">· 1m</span>
            </div>
            
            {/* Content */}
            <p className="text-sm whitespace-pre-wrap break-words">
              {content || 'Your post preview will appear here...'}
            </p>
            
            {/* Actions */}
            <div className="flex items-center justify-between mt-3 text-gray-500">
              <button className="flex items-center gap-2 hover:text-blue-400 transition-colors">
                <MessageCircle className="w-4 h-4" />
                <span className="text-xs">0</span>
              </button>
              <button className="flex items-center gap-2 hover:text-green-400 transition-colors">
                <Share2 className="w-4 h-4" />
                <span className="text-xs">0</span>
              </button>
              <button className="flex items-center gap-2 hover:text-pink-400 transition-colors">
                <Heart className="w-4 h-4" />
                <span className="text-xs">0</span>
              </button>
              <button className="hover:text-blue-400 transition-colors">
                <Bookmark className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// LinkedIn Preview
export function LinkedInPreview({ content, username = 'AISMM Demo' }: PostPreviewProps) {
  return (
    <div className="preview-card bg-white text-gray-900">
      <div className="p-4">
        {/* Header */}
        <div className="flex items-start gap-3 mb-3">
          <div className="w-12 h-12 rounded-full bg-gradient-to-br from-primary to-purple-600 flex-shrink-0" />
          <div className="flex-1">
            <p className="font-semibold text-sm">{username}</p>
            <p className="text-xs text-gray-500">AI Social Media Manager</p>
            <p className="text-xs text-gray-500">1m · 🌐</p>
          </div>
          <button className="text-gray-400 hover:text-gray-600">
            <MoreHorizontal className="w-5 h-5" />
          </button>
        </div>
        
        {/* Content */}
        <p className="text-sm whitespace-pre-wrap break-words mb-3">
          {content || 'Your post preview will appear here...'}
        </p>
        
        {/* Engagement Stats */}
        <div className="flex items-center gap-2 pb-3 border-b border-gray-200 text-xs text-gray-500">
          <span className="flex items-center gap-1">
            <span className="flex -space-x-1">
              <span className="w-4 h-4 rounded-full bg-blue-500 flex items-center justify-center">
                <span className="text-[8px] text-white">👍</span>
              </span>
              <span className="w-4 h-4 rounded-full bg-red-500 flex items-center justify-center">
                <span className="text-[8px] text-white">❤️</span>
              </span>
            </span>
            0
          </span>
          <span className="flex-1" />
          <span>0 comments</span>
          <span>·</span>
          <span>0 reposts</span>
        </div>
        
        {/* Actions */}
        <div className="flex items-center justify-between pt-2 text-gray-600">
          <button className="flex items-center gap-2 px-4 py-2 rounded-lg hover:bg-gray-100 transition-colors">
            <Heart className="w-5 h-5" />
            <span className="text-sm font-medium">Like</span>
          </button>
          <button className="flex items-center gap-2 px-4 py-2 rounded-lg hover:bg-gray-100 transition-colors">
            <MessageCircle className="w-5 h-5" />
            <span className="text-sm font-medium">Comment</span>
          </button>
          <button className="flex items-center gap-2 px-4 py-2 rounded-lg hover:bg-gray-100 transition-colors">
            <Share2 className="w-5 h-5" />
            <span className="text-sm font-medium">Repost</span>
          </button>
        </div>
      </div>
    </div>
  );
}

// Instagram Preview
export function InstagramPreview({ content, username = 'aismm_demo' }: PostPreviewProps) {
  return (
    <div className="preview-card bg-white text-gray-900">
      {/* Header */}
      <div className="flex items-center gap-3 p-3 border-b border-gray-100">
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-yellow-400 via-pink-500 to-purple-600 p-0.5">
          <div className="w-full h-full rounded-full bg-white flex items-center justify-center">
            <div className="w-6 h-6 rounded-full bg-gradient-to-br from-primary to-purple-600" />
          </div>
        </div>
        <span className="font-semibold text-sm">{username}</span>
        <div className="flex-1" />
        <button className="text-gray-600">
          <MoreHorizontal className="w-5 h-5" />
        </button>
      </div>
      
      {/* Image Placeholder */}
      <div className="aspect-square bg-gray-100 flex items-center justify-center">
        <span className="text-gray-400 text-sm">Image preview</span>
      </div>
      
      {/* Actions */}
      <div className="p-3">
        <div className="flex items-center gap-4 mb-2">
          <button className="hover:text-gray-600 transition-colors">
            <Heart className="w-6 h-6" />
          </button>
          <button className="hover:text-gray-600 transition-colors">
            <MessageCircle className="w-6 h-6" />
          </button>
          <button className="hover:text-gray-600 transition-colors">
            <Share2 className="w-6 h-6" />
          </button>
          <div className="flex-1" />
          <button className="hover:text-gray-600 transition-colors">
            <Bookmark className="w-6 h-6" />
          </button>
        </div>
        
        <p className="font-semibold text-sm mb-1">0 likes</p>
        
        {/* Caption */}
        <p className="text-sm">
          <span className="font-semibold">{username}</span>{' '}
          {content || 'Your caption will appear here...'}
        </p>
      </div>
    </div>
  );
}

// Facebook Preview
export function FacebookPreview({ content, username = 'AISMM Demo' }: PostPreviewProps) {
  return (
    <div className="preview-card bg-white text-gray-900">
      <div className="p-4">
        {/* Header */}
        <div className="flex items-start gap-3 mb-3">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary to-purple-600 flex-shrink-0" />
          <div className="flex-1">
            <p className="font-semibold text-sm">{username}</p>
            <p className="text-xs text-gray-500">Just now · 🌐</p>
          </div>
          <button className="text-gray-400 hover:text-gray-600">
            <MoreHorizontal className="w-5 h-5" />
          </button>
        </div>
        
        {/* Content */}
        <p className="text-sm whitespace-pre-wrap break-words mb-3">
          {content || 'Your post preview will appear here...'}
        </p>
        
        {/* Engagement */}
        <div className="flex items-center justify-between py-2 border-y border-gray-200 text-gray-500 text-sm">
          <span>0 reactions</span>
          <span>0 comments · 0 shares</span>
        </div>
        
        {/* Actions */}
        <div className="flex items-center justify-around pt-2 text-gray-600">
          <button className="flex items-center gap-2 px-6 py-2 rounded-lg hover:bg-gray-100 transition-colors">
            <Heart className="w-5 h-5" />
            <span className="text-sm font-medium">Like</span>
          </button>
          <button className="flex items-center gap-2 px-6 py-2 rounded-lg hover:bg-gray-100 transition-colors">
            <MessageCircle className="w-5 h-5" />
            <span className="text-sm font-medium">Comment</span>
          </button>
          <button className="flex items-center gap-2 px-6 py-2 rounded-lg hover:bg-gray-100 transition-colors">
            <Share2 className="w-5 h-5" />
            <span className="text-sm font-medium">Share</span>
          </button>
        </div>
      </div>
    </div>
  );
}

// Combined Preview Component
interface PreviewPanelProps {
  selectedPlatforms: string[];
  content: string;
}

export function PreviewPanel({ selectedPlatforms, content }: PreviewPanelProps) {
  return (
    <div className="space-y-4">
      <h3 className="font-semibold text-sm text-muted-foreground uppercase tracking-wider">
        Live Preview
      </h3>
      
      <div className="space-y-4">
        {selectedPlatforms.includes('twitter') && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs font-medium text-[#1DA1F2]">X (Twitter)</span>
              <span className="text-xs text-muted-foreground">
                {content.length}/280
              </span>
            </div>
            <TwitterPreview platform="twitter" content={content} />
          </div>
        )}
        
        {selectedPlatforms.includes('linkedin') && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs font-medium text-[#0077B5]">LinkedIn</span>
              <span className="text-xs text-muted-foreground">
                {content.length}/3000
              </span>
            </div>
            <LinkedInPreview platform="linkedin" content={content} />
          </div>
        )}
        
        {selectedPlatforms.includes('instagram') && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs font-medium text-[#E4405F]">Instagram</span>
              <span className="text-xs text-muted-foreground">
                {content.length}/2200
              </span>
            </div>
            <InstagramPreview platform="instagram" content={content} />
          </div>
        )}
        
        {selectedPlatforms.includes('facebook') && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs font-medium text-[#1877F2]">Facebook</span>
            </div>
            <FacebookPreview platform="facebook" content={content} />
          </div>
        )}
      </div>
    </div>
  );
}

