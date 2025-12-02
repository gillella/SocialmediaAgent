# 🎨 AG-UI (Generative UI) Components Guide

## Overview

This document describes the dynamic UI component system used in AISMM. Instead of static pages, our agents generate UI components on-the-fly based on the current task context.

## Core Concept: Generative UI

```
Traditional App:          AI-First App (AISMM):
                          
User clicks "Create Post" User says "Create a post"
       ↓                           ↓
Navigate to /create       AI analyzes intent
       ↓                           ↓
Static form appears       AI generates ContentEditor
       ↓                  with context-aware props
User fills form                    ↓
       ↓                  User edits AI draft
Submit                             ↓
                          AI validates & schedules
```

## Component Categories

### 1. Content Creation Components

#### `ContentEditor`
Rich text editor for creating social media posts.

```typescript
interface ContentEditorProps {
  // Initial content (AI-generated draft)
  initialContent?: string;
  
  // Target platform for formatting
  platform: 'twitter' | 'linkedin' | 'instagram' | 'facebook' | 'tiktok';
  
  // Character/length limits
  maxLength?: number;
  
  // AI suggestions panel
  suggestions?: {
    hashtags?: string[];
    emojis?: string[];
    toneAlternatives?: Array<{tone: string; content: string}>;
  };
  
  // Media support
  allowMedia?: boolean;
  mediaTypes?: ('image' | 'video' | 'gif')[];
  
  // Callbacks
  onContentChange?: (content: string) => void;
  onSubmit?: (content: string, media?: File[]) => void;
  onRequestSuggestion?: (type: 'hashtag' | 'emoji' | 'rephrase') => void;
}
```

**Usage Example:**
```typescript
// Agent emits this specification
{
  type: "ui_component",
  component: "ContentEditor",
  props: {
    initialContent: "🚀 Excited to announce our latest feature...",
    platform: "linkedin",
    maxLength: 3000,
    suggestions: {
      hashtags: ["#ProductLaunch", "#Innovation", "#TechNews"],
      toneAlternatives: [
        { tone: "professional", content: "We are pleased to announce..." },
        { tone: "casual", content: "Big news! We just launched..." }
      ]
    },
    allowMedia: true
  }
}
```

#### `PostPreview`
Live preview of how post will appear on each platform.

```typescript
interface PostPreviewProps {
  content: string;
  platform: string;
  media?: string[];
  author: {
    name: string;
    avatar: string;
    handle: string;
  };
  scheduledTime?: Date;
  variant?: 'card' | 'feed' | 'minimal';
}
```

#### `MediaUploader`
Drag-and-drop media upload with AI enhancement options.

```typescript
interface MediaUploaderProps {
  accept: string[];
  maxFiles: number;
  maxSizePerFile: number;
  aiEnhancements?: {
    autoCaption?: boolean;
    suggestAltText?: boolean;
    autoResize?: boolean;
  };
  onUpload: (files: File[]) => void;
}
```

### 2. Scheduling Components

#### `Calendar`
Interactive calendar for scheduling posts.

```typescript
interface CalendarProps {
  // View mode
  view: 'month' | 'week' | 'day';
  
  // Current date focus
  focusDate?: Date;
  
  // Existing scheduled posts
  scheduledPosts?: Array<{
    id: string;
    title: string;
    date: Date;
    platform: string;
    status: 'scheduled' | 'draft' | 'published';
  }>;
  
  // AI-recommended slots
  recommendedSlots?: Array<{
    date: Date;
    score: number;  // 0-100 engagement prediction
    reason: string;
  }>;
  
  // Interaction callbacks
  onSlotSelect?: (date: Date) => void;
  onPostClick?: (postId: string) => void;
  onViewChange?: (view: string) => void;
}
```

**Usage Example:**
```typescript
// Agent suggests optimal posting times
{
  type: "ui_component",
  component: "Calendar",
  props: {
    view: "week",
    focusDate: "2024-12-05",
    recommendedSlots: [
      { date: "2024-12-05T10:30:00Z", score: 92, reason: "Peak LinkedIn engagement" },
      { date: "2024-12-05T14:00:00Z", score: 85, reason: "Good afternoon reach" },
      { date: "2024-12-06T09:00:00Z", score: 88, reason: "High Tuesday morning activity" }
    ],
    scheduledPosts: [
      { id: "1", title: "Product announcement", date: "2024-12-04T15:00:00Z", platform: "twitter" }
    ]
  }
}
```

#### `TimeSlotPicker`
Quick time selection with AI recommendations.

```typescript
interface TimeSlotPickerProps {
  date: Date;
  availableSlots: Date[];
  recommendedSlot?: Date;
  timezone?: string;
  onSelect: (time: Date) => void;
}
```

#### `QueueManager`
Manage post queue with drag-and-drop reordering.

```typescript
interface QueueManagerProps {
  posts: Array<{
    id: string;
    content: string;
    platform: string;
    scheduledTime: Date;
    status: string;
  }>;
  allowReorder?: boolean;
  onReorder?: (newOrder: string[]) => void;
  onEdit?: (postId: string) => void;
  onDelete?: (postId: string) => void;
}
```

### 3. Analytics Components

#### `EngagementChart`
Interactive engagement visualization.

```typescript
interface EngagementChartProps {
  // Data series
  data: Array<{
    date: string;
    impressions: number;
    engagements: number;
    clicks: number;
    shares: number;
  }>;
  
  // Chart configuration
  chartType: 'line' | 'bar' | 'area';
  timeRange: '7d' | '30d' | '90d' | 'custom';
  
  // Interactive features
  comparePeriod?: boolean;
  showTrendline?: boolean;
  
  // AI insights
  insights?: Array<{
    type: 'peak' | 'trend' | 'anomaly';
    message: string;
    dataPoint?: number;
  }>;
}
```

**Usage Example:**
```typescript
// Agent generates analytics visualization
{
  type: "ui_component",
  component: "EngagementChart",
  props: {
    chartType: "area",
    timeRange: "30d",
    data: analyticsData,
    insights: [
      { type: "peak", message: "Your Tuesday post got 3x more engagement than average" },
      { type: "trend", message: "Engagement up 25% compared to last month" }
    ],
    showTrendline: true
  }
}
```

#### `MetricsCard`
Single metric display with comparison.

```typescript
interface MetricsCardProps {
  label: string;
  value: number;
  unit?: string;
  change?: {
    value: number;
    period: string;
    direction: 'up' | 'down' | 'neutral';
  };
  sparkline?: number[];
  icon?: string;
}
```

#### `PerformanceTable`
Detailed post performance breakdown.

```typescript
interface PerformanceTableProps {
  posts: Array<{
    id: string;
    content: string;
    platform: string;
    publishedAt: Date;
    metrics: {
      impressions: number;
      engagements: number;
      engagementRate: number;
      clicks: number;
    };
  }>;
  sortBy?: string;
  sortDirection?: 'asc' | 'desc';
  columns?: string[];
  onSort?: (column: string) => void;
  onRowClick?: (postId: string) => void;
}
```

### 4. Social Inbox Components

#### `InboxThread`
Conversation thread display with AI suggestions.

```typescript
interface InboxThreadProps {
  // Thread data
  thread: {
    id: string;
    platform: string;
    participant: {
      name: string;
      avatar: string;
      handle: string;
    };
    messages: Array<{
      id: string;
      content: string;
      sender: 'them' | 'us';
      timestamp: Date;
    }>;
  };
  
  // AI features
  sentiment?: 'positive' | 'neutral' | 'negative';
  priority?: 'high' | 'medium' | 'low';
  suggestedReplies?: string[];
  
  // Actions
  onReply?: (content: string) => void;
  onArchive?: () => void;
  onFlag?: () => void;
}
```

#### `MessageComposer`
Reply composer with AI suggestions.

```typescript
interface MessageComposerProps {
  recipientName: string;
  platform: string;
  previousMessages?: string[];
  suggestions?: string[];
  onSend: (content: string) => void;
}
```

#### `InboxOverview`
Unified inbox summary.

```typescript
interface InboxOverviewProps {
  threads: Array<{
    id: string;
    platform: string;
    preview: string;
    unread: boolean;
    priority: string;
    lastActivity: Date;
  }>;
  filters?: {
    platform?: string;
    priority?: string;
    unreadOnly?: boolean;
  };
  onThreadSelect: (threadId: string) => void;
  onFilterChange: (filters: object) => void;
}
```

### 5. Collaboration Components

#### `ApprovalForm`
Content approval workflow.

```typescript
interface ApprovalFormProps {
  post: {
    id: string;
    content: string;
    platform: string;
    scheduledTime?: Date;
    author: string;
  };
  
  status: 'pending' | 'approved' | 'rejected' | 'changes_requested';
  
  comments?: Array<{
    author: string;
    content: string;
    timestamp: Date;
  }>;
  
  onApprove?: () => void;
  onReject?: (reason: string) => void;
  onRequestChanges?: (feedback: string) => void;
  onComment?: (comment: string) => void;
}
```

#### `TeamSelector`
Assign content to team members.

```typescript
interface TeamSelectorProps {
  teamMembers: Array<{
    id: string;
    name: string;
    avatar: string;
    role: string;
    workload: number;  // Current assigned items
  }>;
  selectedIds?: string[];
  allowMultiple?: boolean;
  showWorkload?: boolean;
  onSelect: (memberIds: string[]) => void;
}
```

## Component Rendering System

### Frontend Implementation

```typescript
// hooks/useAgentStream.ts
import { useStream, uiMessageReducer } from "@langchain/langgraph-sdk/react-ui";

export function useAgentStream() {
  const { thread, submit, isLoading, error } = useStream({
    apiUrl: process.env.NEXT_PUBLIC_LANGGRAPH_API_URL,
    assistantId: "social-media-supervisor",
    onCustomEvent: (event, options) => {
      // Handle UI component events
      if (event.type === 'ui_component') {
        options.mutate((prev) => ({
          ...prev,
          ui: uiMessageReducer(prev.ui ?? [], event)
        }));
      }
    },
  });

  return { thread, submit, isLoading, error };
}
```

```typescript
// components/DynamicUIRenderer.tsx
import React, { Suspense, lazy } from 'react';

const COMPONENT_MAP = {
  ContentEditor: lazy(() => import('./agui/ContentEditor')),
  PostPreview: lazy(() => import('./agui/PostPreview')),
  Calendar: lazy(() => import('./agui/Calendar')),
  EngagementChart: lazy(() => import('./agui/EngagementChart')),
  InboxThread: lazy(() => import('./agui/InboxThread')),
  ApprovalForm: lazy(() => import('./agui/ApprovalForm')),
  // ... more components
};

interface Props {
  components: Array<{
    id: string;
    type: keyof typeof COMPONENT_MAP;
    props: Record<string, any>;
  }>;
  onInteraction: (componentId: string, action: string, data: any) => void;
}

export function DynamicUIRenderer({ components, onInteraction }: Props) {
  return (
    <div className="space-y-4">
      {components.map((spec) => {
        const Component = COMPONENT_MAP[spec.type];
        if (!Component) return null;
        
        return (
          <Suspense key={spec.id} fallback={<ComponentSkeleton />}>
            <Component
              {...spec.props}
              onAction={(action: string, data: any) => 
                onInteraction(spec.id, action, data)
              }
            />
          </Suspense>
        );
      })}
    </div>
  );
}
```

## Backend: Emitting UI Components

```python
# backend/agents/content_agent.py
from langgraph.graph import StateGraph
from typing import TypedDict, List

def emit_ui_component(component_type: str, props: dict) -> dict:
    """Helper to emit UI component specifications."""
    return {
        "type": "ui_component",
        "id": str(uuid.uuid4()),
        "component": component_type,
        "props": props,
        "timestamp": datetime.now().isoformat()
    }

async def content_creation_node(state: ContentState, config: RunnableConfig):
    """Node that handles content creation with dynamic UI."""
    
    # Get the stream writer for custom events
    writer = get_stream_writer(config)
    
    # Generate content draft
    draft = await generate_content_draft(state)
    
    # Emit the content editor UI
    await writer({
        **emit_ui_component("ContentEditor", {
            "initialContent": draft,
            "platform": state["target_platform"],
            "maxLength": PLATFORM_LIMITS[state["target_platform"]],
            "suggestions": await generate_suggestions(draft, state["target_platform"])
        }),
    })
    
    # Emit preview component
    await writer({
        **emit_ui_component("PostPreview", {
            "content": draft,
            "platform": state["target_platform"],
            "author": state["user_profile"]
        }),
    })
    
    return {
        "draft_content": draft,
        "task_stage": "awaiting_user_review"
    }
```

## Styling Guidelines

### Design Tokens

```css
/* styles/tokens.css */
:root {
  /* Colors */
  --color-primary: #6366f1;
  --color-secondary: #8b5cf6;
  --color-success: #10b981;
  --color-warning: #f59e0b;
  --color-error: #ef4444;
  
  /* Platform colors */
  --color-twitter: #1da1f2;
  --color-linkedin: #0077b5;
  --color-instagram: #e4405f;
  --color-facebook: #1877f2;
  --color-tiktok: #000000;
  
  /* Spacing */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  
  /* Radius */
  --radius-sm: 0.375rem;
  --radius-md: 0.5rem;
  --radius-lg: 0.75rem;
  --radius-xl: 1rem;
  
  /* Shadows */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}
```

### Component Base Styles

```typescript
// All AG-UI components should extend this base
const baseComponentStyles = {
  // Container
  container: "rounded-xl border border-slate-200 bg-white shadow-sm p-4",
  
  // Interactive states
  interactive: "transition-all duration-200 hover:shadow-md",
  
  // Dark mode support
  dark: "dark:bg-slate-800 dark:border-slate-700",
};
```

## Best Practices

### 1. Progressive Enhancement
Components should work with minimal props and enhance with more data:

```typescript
// Basic usage
<EngagementChart data={data} chartType="line" timeRange="7d" />

// Enhanced with AI insights
<EngagementChart 
  data={data} 
  chartType="line" 
  timeRange="7d"
  insights={aiInsights}
  showTrendline
  comparePeriod
/>
```

### 2. Loading States
Every component should handle loading gracefully:

```typescript
function ContentEditor({ initialContent, isLoading, ...props }) {
  if (isLoading) {
    return <ContentEditorSkeleton />;
  }
  
  return <ActualContentEditor content={initialContent} {...props} />;
}
```

### 3. Error Boundaries
Wrap dynamic components in error boundaries:

```typescript
<ErrorBoundary fallback={<ComponentErrorFallback />}>
  <DynamicUIRenderer components={uiComponents} />
</ErrorBoundary>
```

### 4. Accessibility
All components must be accessible:

```typescript
// Good
<button 
  aria-label="Schedule post for Tuesday at 10:30 AM"
  onClick={handleSchedule}
>
  Schedule
</button>

// Bad
<div onClick={handleSchedule}>Schedule</div>
```

