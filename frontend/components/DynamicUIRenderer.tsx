"use client";

import React, { Suspense, lazy, ComponentType } from "react";
import { motion, AnimatePresence } from "framer-motion";

// Lazy load UI components
const ContentEditor = lazy(() => import("./agui/ContentEditor"));
const PostPreview = lazy(() => import("./agui/PostPreview"));
const Calendar = lazy(() => import("./agui/Calendar"));
const EngagementChart = lazy(() => import("./agui/EngagementChart"));
const MetricsCard = lazy(() => import("./agui/MetricsCard"));

// Component registry mapping type names to React components
const COMPONENT_MAP: Record<string, ComponentType<any>> = {
  ContentEditor,
  PostPreview,
  Calendar,
  EngagementChart,
  MetricsCard,
};

interface UIComponentSpec {
  id: string;
  type: string;
  props: Record<string, any>;
}

interface DynamicUIRendererProps {
  components: UIComponentSpec[];
  onInteraction?: (componentId: string, action: string, data: any) => void;
}

/**
 * Loading skeleton for components
 */
function ComponentSkeleton() {
  return (
    <div className="rounded-xl border bg-card p-6 animate-pulse">
      <div className="h-4 bg-muted rounded w-1/4 mb-4" />
      <div className="space-y-3">
        <div className="h-3 bg-muted rounded w-full" />
        <div className="h-3 bg-muted rounded w-5/6" />
        <div className="h-3 bg-muted rounded w-4/6" />
      </div>
    </div>
  );
}

/**
 * Error boundary fallback
 */
function ComponentError({ componentType }: { componentType: string }) {
  return (
    <div className="rounded-xl border border-destructive/50 bg-destructive/10 p-6">
      <p className="text-sm text-destructive">
        Failed to load component: {componentType}
      </p>
    </div>
  );
}

/**
 * Renders dynamically generated UI components from the agent.
 * 
 * This component receives specifications from the agent and renders
 * the appropriate React components with their props.
 */
export function DynamicUIRenderer({
  components,
  onInteraction,
}: DynamicUIRendererProps) {
  if (!components || components.length === 0) {
    return null;
  }

  return (
    <div className="space-y-4 mt-4">
      <AnimatePresence mode="popLayout">
        {components.map((spec, index) => {
          const Component = COMPONENT_MAP[spec.type];

          if (!Component) {
            console.warn(`Unknown component type: ${spec.type}`);
            return (
              <motion.div
                key={spec.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ delay: index * 0.1 }}
              >
                <ComponentError componentType={spec.type} />
              </motion.div>
            );
          }

          return (
            <motion.div
              key={spec.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ delay: index * 0.1 }}
            >
              <Suspense fallback={<ComponentSkeleton />}>
                <Component
                  {...spec.props}
                  onAction={(action: string, data: any) =>
                    onInteraction?.(spec.id, action, data)
                  }
                />
              </Suspense>
            </motion.div>
          );
        })}
      </AnimatePresence>
    </div>
  );
}

export default DynamicUIRenderer;

