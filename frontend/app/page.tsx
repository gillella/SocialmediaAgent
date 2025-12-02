"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { 
  Sparkles, 
  Calendar, 
  BarChart3, 
  MessageSquare, 
  Zap, 
  Users,
  ArrowRight,
  Twitter,
  Linkedin,
  Instagram,
} from "lucide-react";
import Link from "next/link";

const features = [
  {
    icon: Sparkles,
    title: "AI Content Creation",
    description: "Generate engaging posts with AI assistance, adapted for each platform.",
    color: "from-violet-500 to-purple-500",
  },
  {
    icon: Calendar,
    title: "Smart Scheduling",
    description: "AI finds the optimal times to post based on your audience activity.",
    color: "from-blue-500 to-cyan-500",
  },
  {
    icon: BarChart3,
    title: "Analytics & Insights",
    description: "Understand your performance with AI-powered analytics and recommendations.",
    color: "from-emerald-500 to-teal-500",
  },
  {
    icon: MessageSquare,
    title: "Social Inbox",
    description: "Manage all conversations in one place with AI-prioritized messages.",
    color: "from-orange-500 to-amber-500",
  },
  {
    icon: Zap,
    title: "Automation",
    description: "Set up automated workflows and content recycling with AI triggers.",
    color: "from-pink-500 to-rose-500",
  },
  {
    icon: Users,
    title: "Collaboration",
    description: "Work with your team using AI-assisted approval workflows.",
    color: "from-indigo-500 to-blue-500",
  },
];

const platforms = [
  { name: "Twitter/X", icon: Twitter, color: "text-twitter" },
  { name: "LinkedIn", icon: Linkedin, color: "text-linkedin" },
  { name: "Instagram", icon: Instagram, color: "text-instagram" },
];

export default function HomePage() {
  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="fixed top-0 left-0 right-0 z-50 glass border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-purple-600 flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <span className="font-bold text-xl">AISMM</span>
            </div>
            <nav className="flex items-center gap-6">
              <Link 
                href="/chat" 
                className="px-4 py-2 rounded-full bg-primary text-primary-foreground font-medium hover:bg-primary/90 transition-colors flex items-center gap-2"
              >
                Open Dashboard
                <ArrowRight className="w-4 h-4" />
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-6">
              <span className="gradient-text">AI-First</span> Social Media
              <br />
              Management
            </h1>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto mb-8">
              The future of social media management. Chat with AI to create, schedule, 
              and optimize your content across all platforms.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Link
                href="/chat"
                className="px-8 py-4 rounded-full bg-primary text-primary-foreground font-semibold text-lg hover:bg-primary/90 transition-all hover:scale-105 flex items-center gap-2"
              >
                <Sparkles className="w-5 h-5" />
                Start Creating
              </Link>
              <button className="px-8 py-4 rounded-full border-2 border-primary/20 font-semibold text-lg hover:border-primary/40 transition-colors">
                Watch Demo
              </button>
            </div>
          </motion.div>

          {/* Platform badges */}
          <motion.div 
            className="mt-12 flex items-center justify-center gap-4 flex-wrap"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3, duration: 0.5 }}
          >
            <span className="text-sm text-muted-foreground">Supports:</span>
            {platforms.map((platform) => (
              <div 
                key={platform.name}
                className="flex items-center gap-2 px-4 py-2 rounded-full bg-card border shadow-sm"
              >
                <platform.icon className={`w-4 h-4 ${platform.color}`} />
                <span className="text-sm font-medium">{platform.name}</span>
              </div>
            ))}
            <span className="text-sm text-muted-foreground">+ more</span>
          </motion.div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <motion.div 
            className="text-center mb-16"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Everything you need, powered by AI
            </h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Dynamic interfaces that adapt to your task. Just tell the AI what you want to do.
            </p>
          </motion.div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                className="group p-6 rounded-2xl bg-card border hover:shadow-xl transition-all duration-300"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
              >
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${feature.color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <feature.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
                <p className="text-muted-foreground">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-20 px-4 bg-gradient-to-b from-transparent to-muted/30">
        <div className="max-w-5xl mx-auto">
          <motion.div 
            className="text-center mb-16"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              How it works
            </h2>
            <p className="text-lg text-muted-foreground">
              Just chat naturally. The AI handles the rest.
            </p>
          </motion.div>

          <div className="space-y-8">
            {[
              {
                step: "01",
                title: "Tell the AI what you need",
                description: '"Create a LinkedIn post about our product launch" or "Show me my best performing posts"',
                example: "Create a Twitter thread about 5 productivity tips",
              },
              {
                step: "02",
                title: "AI generates dynamic UI",
                description: "The right tools appear: content editors, calendars, analytics charts, or message composers.",
                example: "Content Editor with AI draft + Preview + Suggestions",
              },
              {
                step: "03",
                title: "Review, edit, and publish",
                description: "Fine-tune the AI suggestions, schedule your content, and watch your engagement grow.",
                example: "One-click scheduling at optimal times",
              },
            ].map((item, index) => (
              <motion.div
                key={item.step}
                className="flex gap-6 items-start"
                initial={{ opacity: 0, x: -20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.2 }}
              >
                <div className="flex-shrink-0 w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center">
                  <span className="text-2xl font-bold text-primary">{item.step}</span>
                </div>
                <div className="flex-1">
                  <h3 className="text-xl font-semibold mb-2">{item.title}</h3>
                  <p className="text-muted-foreground mb-3">{item.description}</p>
                  <code className="px-3 py-1.5 rounded-lg bg-muted text-sm font-mono">
                    {item.example}
                  </code>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4">
        <div className="max-w-3xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            className="p-12 rounded-3xl bg-gradient-to-br from-primary/10 via-purple-500/10 to-pink-500/10 border"
          >
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Ready to transform your social media?
            </h2>
            <p className="text-lg text-muted-foreground mb-8">
              Start creating amazing content with AI assistance today.
            </p>
            <Link
              href="/chat"
              className="inline-flex items-center gap-2 px-8 py-4 rounded-full bg-primary text-primary-foreground font-semibold text-lg hover:bg-primary/90 transition-all hover:scale-105"
            >
              <Sparkles className="w-5 h-5" />
              Get Started Free
              <ArrowRight className="w-5 h-5" />
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 border-t">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-lg bg-gradient-to-br from-primary to-purple-600 flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-white" />
            </div>
            <span className="font-semibold">AISMM</span>
          </div>
          <p className="text-sm text-muted-foreground">
            AI-Powered Social Media Management
          </p>
        </div>
      </footer>
    </div>
  );
}

