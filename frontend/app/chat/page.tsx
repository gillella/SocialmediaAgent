"use client";

import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Send,
  Sparkles,
  Menu,
  Calendar,
  BarChart3,
  MessageSquare,
  Settings,
  Plus,
  ChevronRight,
  Twitter,
  Linkedin,
  Instagram,
} from "lucide-react";
import { DynamicUIRenderer } from "@/components/DynamicUIRenderer";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { useAgentStream } from "@/hooks/useAgentStream";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  uiComponents?: any[];
}

const quickActions = [
  { label: "Create a post", icon: Sparkles, prompt: "Create a post for LinkedIn about" },
  { label: "Schedule content", icon: Calendar, prompt: "Schedule a post for" },
  { label: "View analytics", icon: BarChart3, prompt: "Show me my analytics for the past week" },
  { label: "Check inbox", icon: MessageSquare, prompt: "Check my social inbox" },
];

const connectedPlatforms = [
  { name: "Twitter", icon: Twitter, connected: true },
  { name: "LinkedIn", icon: Linkedin, connected: true },
  { name: "Instagram", icon: Instagram, connected: false },
];

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "welcome",
      role: "assistant",
      content: "👋 Hi! I'm your AI social media assistant. I can help you create content, schedule posts, analyze performance, and manage your social inbox. What would you like to do today?",
    },
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const { sendMessage, streamingContent, uiComponents } = useAgentStream();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingContent]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      // In production, this would use the actual agent stream
      // For now, simulate a response
      await new Promise((resolve) => setTimeout(resolve, 1500));

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: getSimulatedResponse(input),
        uiComponents: getSimulatedUIComponents(input),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error("Error sending message:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickAction = (prompt: string) => {
    setInput(prompt + " ");
    inputRef.current?.focus();
  };

  return (
    <div className="h-screen flex overflow-hidden bg-gradient-to-br from-slate-50 via-white to-violet-50 dark:from-slate-950 dark:via-slate-900 dark:to-violet-950">
      {/* Sidebar */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.aside
            initial={{ width: 0, opacity: 0 }}
            animate={{ width: 280, opacity: 1 }}
            exit={{ width: 0, opacity: 0 }}
            className="border-r bg-card/50 backdrop-blur-sm flex flex-col"
          >
            {/* Logo */}
            <div className="p-4 border-b">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-purple-600 flex items-center justify-center">
                  <Sparkles className="w-5 h-5 text-white" />
                </div>
                <span className="font-bold text-lg">AISMM</span>
              </div>
            </div>

            {/* New Chat Button */}
            <div className="p-3">
              <button className="w-full flex items-center gap-2 px-4 py-3 rounded-xl border-2 border-dashed border-primary/30 text-primary hover:bg-primary/5 transition-colors">
                <Plus className="w-5 h-5" />
                <span className="font-medium">New Conversation</span>
              </button>
            </div>

            {/* Connected Platforms */}
            <div className="p-4">
              <h3 className="text-xs font-semibold uppercase text-muted-foreground mb-3">
                Connected Platforms
              </h3>
              <div className="space-y-2">
                {connectedPlatforms.map((platform) => (
                  <div
                    key={platform.name}
                    className="flex items-center justify-between p-2 rounded-lg hover:bg-muted/50 transition-colors"
                  >
                    <div className="flex items-center gap-2">
                      <platform.icon className="w-4 h-4" />
                      <span className="text-sm">{platform.name}</span>
                    </div>
                    <span
                      className={`w-2 h-2 rounded-full ${
                        platform.connected ? "bg-emerald-500" : "bg-muted"
                      }`}
                    />
                  </div>
                ))}
              </div>
            </div>

            {/* Quick Stats */}
            <div className="p-4 mt-auto border-t">
              <h3 className="text-xs font-semibold uppercase text-muted-foreground mb-3">
                Today's Activity
              </h3>
              <div className="grid grid-cols-2 gap-2">
                <div className="p-3 rounded-lg bg-muted/50">
                  <p className="text-2xl font-bold">12</p>
                  <p className="text-xs text-muted-foreground">Scheduled</p>
                </div>
                <div className="p-3 rounded-lg bg-muted/50">
                  <p className="text-2xl font-bold">3.2k</p>
                  <p className="text-xs text-muted-foreground">Impressions</p>
                </div>
              </div>
            </div>

            {/* Settings */}
            <div className="p-3 border-t">
              <button className="w-full flex items-center gap-2 px-4 py-2 rounded-lg hover:bg-muted/50 transition-colors text-muted-foreground">
                <Settings className="w-4 h-4" />
                <span className="text-sm">Settings</span>
              </button>
            </div>
          </motion.aside>
        )}
      </AnimatePresence>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="h-14 border-b glass flex items-center px-4 gap-4">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 rounded-lg hover:bg-muted/50 transition-colors"
          >
            <Menu className="w-5 h-5" />
          </button>
          <div className="flex-1">
            <h1 className="font-semibold">Social Media Assistant</h1>
          </div>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.map((message) => (
            <ChatMessage key={message.id} message={message} />
          ))}

          {/* Streaming response */}
          {isLoading && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex gap-3"
            >
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary to-purple-600 flex items-center justify-center flex-shrink-0">
                <Sparkles className="w-4 h-4 text-white" />
              </div>
              <div className="flex-1 p-4 rounded-2xl bg-card border">
                <div className="flex items-center gap-1">
                  <span className="typing-dot w-2 h-2 rounded-full bg-primary/60" />
                  <span className="typing-dot w-2 h-2 rounded-full bg-primary/60" />
                  <span className="typing-dot w-2 h-2 rounded-full bg-primary/60" />
                </div>
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Quick Actions (show when empty) */}
        {messages.length === 1 && (
          <div className="px-4 pb-4">
            <p className="text-sm text-muted-foreground mb-3">Quick actions:</p>
            <div className="flex flex-wrap gap-2">
              {quickActions.map((action) => (
                <button
                  key={action.label}
                  onClick={() => handleQuickAction(action.prompt)}
                  className="flex items-center gap-2 px-4 py-2 rounded-full border bg-card hover:bg-muted/50 transition-colors"
                >
                  <action.icon className="w-4 h-4 text-primary" />
                  <span className="text-sm">{action.label}</span>
                  <ChevronRight className="w-3 h-3 text-muted-foreground" />
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Input */}
        <div className="p-4 border-t glass">
          <form onSubmit={handleSubmit} className="max-w-4xl mx-auto">
            <div className="relative flex items-end gap-2">
              <div className="flex-1 relative">
                <textarea
                  ref={inputRef}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                      e.preventDefault();
                      handleSubmit(e);
                    }
                  }}
                  placeholder="Ask me to create content, schedule posts, or analyze your performance..."
                  className="w-full resize-none rounded-2xl border bg-background px-4 py-3 pr-12 focus:outline-none focus:ring-2 focus:ring-primary/50 min-h-[52px] max-h-[200px]"
                  rows={1}
                />
              </div>
              <button
                type="submit"
                disabled={!input.trim() || isLoading}
                className="p-3 rounded-xl bg-primary text-primary-foreground hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

// Simulated responses for demo purposes
function getSimulatedResponse(input: string): string {
  const lowerInput = input.toLowerCase();
  
  if (lowerInput.includes("create") || lowerInput.includes("post") || lowerInput.includes("write")) {
    return "I've created a draft for your post. You can edit it in the content editor below, and I'll help you refine it further. I've also added some hashtag suggestions based on your topic.";
  }
  
  if (lowerInput.includes("schedule") || lowerInput.includes("when")) {
    return "I've analyzed your audience's activity patterns. Here are the best times to post this week. The calendar below shows my recommendations - the highlighted slots typically see the highest engagement.";
  }
  
  if (lowerInput.includes("analytics") || lowerInput.includes("performance") || lowerInput.includes("stats")) {
    return "Here's your performance summary. Your engagement is up 15% compared to last week! I've highlighted some key insights and opportunities for improvement.";
  }
  
  if (lowerInput.includes("inbox") || lowerInput.includes("messages") || lowerInput.includes("dm")) {
    return "📥 The Social Inbox feature is coming soon! You'll be able to manage all your messages, comments, and mentions from one place with AI-prioritized conversations.";
  }
  
  return "I can help you with that! Would you like me to create content, schedule posts, or show you some analytics? Just let me know what you'd like to focus on.";
}

function getSimulatedUIComponents(input: string): any[] {
  const lowerInput = input.toLowerCase();
  
  if (lowerInput.includes("create") || lowerInput.includes("post") || lowerInput.includes("write")) {
    return [
      {
        type: "ContentEditor",
        props: {
          initialContent: "🚀 Excited to share something new with you all!\n\nWe've been working hard on [topic] and the results are incredible.\n\nHere's what you need to know:\n• Key point 1\n• Key point 2\n• Key point 3\n\nWhat do you think? Drop a comment below! 👇",
          platform: "linkedin",
          maxLength: 3000,
          suggestions: {
            hashtags: ["#Innovation", "#Tech", "#Business", "#Productivity", "#Growth"],
          },
        },
      },
    ];
  }
  
  if (lowerInput.includes("schedule")) {
    return [
      {
        type: "Calendar",
        props: {
          view: "week",
          recommendedSlots: [
            { datetime: "2024-12-05T10:30:00Z", score: 92, reason: "Peak LinkedIn engagement" },
            { datetime: "2024-12-05T14:00:00Z", score: 85, reason: "Good afternoon reach" },
          ],
        },
      },
    ];
  }
  
  if (lowerInput.includes("analytics")) {
    return [
      {
        type: "EngagementChart",
        props: {
          chartType: "area",
          timeRange: "7d",
          data: [],
        },
      },
    ];
  }
  
  return [];
}

