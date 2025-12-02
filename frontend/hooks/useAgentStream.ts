"use client";

import { useState, useCallback, useRef } from "react";

interface UIComponent {
  id: string;
  type: string;
  props: Record<string, any>;
}

interface StreamOptions {
  onMessage?: (content: string) => void;
  onUIComponent?: (component: UIComponent) => void;
  onError?: (error: Error) => void;
  onComplete?: () => void;
}

/**
 * Custom hook for streaming from LangGraph agents.
 * 
 * This hook handles:
 * - Streaming text responses
 * - Dynamic UI component events
 * - Human-in-the-loop interrupts
 * - Error handling
 */
export function useAgentStream() {
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingContent, setStreamingContent] = useState("");
  const [uiComponents, setUIComponents] = useState<UIComponent[]>([]);
  const [error, setError] = useState<Error | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const sendMessage = useCallback(
    async (
      message: string,
      threadId: string,
      options: StreamOptions = {}
    ) => {
      // Cancel any existing stream
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }

      abortControllerRef.current = new AbortController();
      setIsStreaming(true);
      setStreamingContent("");
      setUIComponents([]);
      setError(null);

      try {
        const apiUrl = process.env.NEXT_PUBLIC_LANGGRAPH_API_URL || "http://localhost:2024";
        
        const response = await fetch(`${apiUrl}/runs/stream`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            assistant_id: "social_media_supervisor",
            thread_id: threadId,
            input: {
              messages: [{ role: "user", content: message }],
            },
            stream_mode: ["values", "custom"],
          }),
          signal: abortControllerRef.current.signal,
        });

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body?.getReader();
        if (!reader) {
          throw new Error("No response body");
        }

        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() || "";

          for (const line of lines) {
            if (line.startsWith("data: ")) {
              try {
                const data = JSON.parse(line.slice(6));
                handleStreamEvent(data, options);
              } catch (e) {
                // Ignore JSON parse errors for partial data
              }
            }
          }
        }

        options.onComplete?.();
      } catch (err) {
        if (err instanceof Error && err.name !== "AbortError") {
          setError(err);
          options.onError?.(err);
        }
      } finally {
        setIsStreaming(false);
      }
    },
    []
  );

  const handleStreamEvent = useCallback(
    (data: any, options: StreamOptions) => {
      // Handle different event types
      if (data.type === "message" || data.type === "text") {
        setStreamingContent((prev) => prev + (data.content || ""));
        options.onMessage?.(data.content || "");
      } else if (data.type === "ui_component") {
        const component: UIComponent = {
          id: data.id || crypto.randomUUID(),
          type: data.component,
          props: data.props || {},
        };
        setUIComponents((prev) => [...prev, component]);
        options.onUIComponent?.(component);
      } else if (data.type === "values") {
        // Handle full state update
        const messages = data.messages || [];
        const lastMessage = messages[messages.length - 1];
        if (lastMessage?.content) {
          setStreamingContent(lastMessage.content);
        }
      }
    },
    []
  );

  const cancelStream = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
  }, []);

  const clearUIComponents = useCallback(() => {
    setUIComponents([]);
  }, []);

  const sendUIResponse = useCallback(
    async (
      threadId: string,
      componentId: string,
      action: string,
      data: any
    ) => {
      try {
        const apiUrl = process.env.NEXT_PUBLIC_LANGGRAPH_API_URL || "http://localhost:2024";
        
        await fetch(`${apiUrl}/threads/${threadId}/resume`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            action,
            component_id: componentId,
            data,
          }),
        });
      } catch (err) {
        if (err instanceof Error) {
          setError(err);
        }
      }
    },
    []
  );

  return {
    // State
    isStreaming,
    streamingContent,
    uiComponents,
    error,

    // Actions
    sendMessage,
    cancelStream,
    clearUIComponents,
    sendUIResponse,
  };
}

// Type definitions for external use
export type { UIComponent, StreamOptions };

