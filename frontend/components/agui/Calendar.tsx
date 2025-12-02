"use client";

import React, { useState, useMemo } from "react";
import { motion } from "framer-motion";
import {
  ChevronLeft,
  ChevronRight,
  Clock,
  Sparkles,
  Calendar as CalendarIcon,
} from "lucide-react";
import {
  format,
  addDays,
  startOfWeek,
  endOfWeek,
  eachDayOfInterval,
  isSameDay,
  isToday,
  parseISO,
} from "date-fns";

interface RecommendedSlot {
  datetime: string;
  score: number;
  reason: string;
}

interface ScheduledPost {
  id: string;
  title: string;
  platform: string;
  scheduledTime: string;
  status: string;
}

interface CalendarProps {
  view?: "week" | "month";
  focusDate?: string;
  recommendedSlots?: RecommendedSlot[];
  scheduledPosts?: ScheduledPost[];
  onAction?: (action: string, data: any) => void;
}

const HOURS = Array.from({ length: 24 }, (_, i) => i);

export function Calendar({
  view = "week",
  focusDate,
  recommendedSlots = [],
  scheduledPosts = [],
  onAction,
}: CalendarProps) {
  const [currentDate, setCurrentDate] = useState(
    focusDate ? parseISO(focusDate) : new Date()
  );
  const [selectedSlot, setSelectedSlot] = useState<RecommendedSlot | null>(null);

  const weekDays = useMemo(() => {
    const start = startOfWeek(currentDate, { weekStartsOn: 1 });
    const end = endOfWeek(currentDate, { weekStartsOn: 1 });
    return eachDayOfInterval({ start, end });
  }, [currentDate]);

  const getSlotForDateTime = (date: Date, hour: number) => {
    return recommendedSlots.find((slot) => {
      const slotDate = parseISO(slot.datetime);
      return isSameDay(slotDate, date) && slotDate.getHours() === hour;
    });
  };

  const getPostForDateTime = (date: Date, hour: number) => {
    return scheduledPosts.find((post) => {
      const postDate = parseISO(post.scheduledTime);
      return isSameDay(postDate, date) && postDate.getHours() === hour;
    });
  };

  const handleSlotClick = (slot: RecommendedSlot) => {
    setSelectedSlot(slot);
    onAction?.("select_time", { datetime: slot.datetime });
  };

  const navigateWeek = (direction: "prev" | "next") => {
    setCurrentDate((prev) => addDays(prev, direction === "next" ? 7 : -7));
  };

  return (
    <div className="rounded-xl border bg-card overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b bg-muted/30">
        <div className="flex items-center gap-2">
          <CalendarIcon className="w-5 h-5 text-primary" />
          <span className="font-medium">Schedule Post</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => navigateWeek("prev")}
            className="p-2 rounded-lg hover:bg-muted transition-colors"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <span className="text-sm font-medium min-w-[120px] text-center">
            {format(weekDays[0], "MMM d")} - {format(weekDays[6], "MMM d, yyyy")}
          </span>
          <button
            onClick={() => navigateWeek("next")}
            className="p-2 rounded-lg hover:bg-muted transition-colors"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Recommended slots summary */}
      {recommendedSlots.length > 0 && (
        <div className="px-4 py-3 border-b bg-primary/5">
          <div className="flex items-center gap-2 mb-2">
            <Sparkles className="w-4 h-4 text-primary" />
            <span className="text-sm font-medium">AI Recommended Times</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {recommendedSlots.slice(0, 4).map((slot, index) => (
              <button
                key={index}
                onClick={() => handleSlotClick(slot)}
                className={`px-3 py-1.5 rounded-lg text-sm border transition-colors flex items-center gap-2 ${
                  selectedSlot?.datetime === slot.datetime
                    ? "bg-primary text-primary-foreground border-primary"
                    : "bg-card hover:bg-muted"
                }`}
              >
                <Clock className="w-3 h-3" />
                {format(parseISO(slot.datetime), "EEE, MMM d 'at' h:mm a")}
                <span
                  className={`text-xs px-1.5 py-0.5 rounded-full ${
                    selectedSlot?.datetime === slot.datetime
                      ? "bg-white/20"
                      : "bg-primary/10 text-primary"
                  }`}
                >
                  {slot.score}%
                </span>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Calendar grid */}
      <div className="overflow-x-auto">
        <div className="min-w-[800px]">
          {/* Day headers */}
          <div className="grid grid-cols-8 border-b">
            <div className="p-2 text-xs text-muted-foreground" />
            {weekDays.map((day) => (
              <div
                key={day.toISOString()}
                className={`p-2 text-center border-l ${
                  isToday(day) ? "bg-primary/5" : ""
                }`}
              >
                <div
                  className={`text-xs uppercase ${
                    isToday(day) ? "text-primary font-semibold" : "text-muted-foreground"
                  }`}
                >
                  {format(day, "EEE")}
                </div>
                <div
                  className={`text-lg font-semibold ${
                    isToday(day) ? "text-primary" : ""
                  }`}
                >
                  {format(day, "d")}
                </div>
              </div>
            ))}
          </div>

          {/* Time slots */}
          <div className="max-h-[400px] overflow-y-auto">
            {HOURS.filter((h) => h >= 6 && h <= 22).map((hour) => (
              <div key={hour} className="grid grid-cols-8 border-b">
                <div className="p-2 text-xs text-muted-foreground text-right pr-3">
                  {format(new Date().setHours(hour, 0), "h a")}
                </div>
                {weekDays.map((day) => {
                  const slot = getSlotForDateTime(day, hour);
                  const post = getPostForDateTime(day, hour);

                  return (
                    <div
                      key={day.toISOString()}
                      className={`p-1 border-l min-h-[50px] ${
                        isToday(day) ? "bg-primary/5" : ""
                      }`}
                    >
                      {slot && !post && (
                        <motion.button
                          initial={{ opacity: 0, scale: 0.9 }}
                          animate={{ opacity: 1, scale: 1 }}
                          whileHover={{ scale: 1.02 }}
                          onClick={() => handleSlotClick(slot)}
                          className={`w-full p-1.5 rounded text-xs ${
                            selectedSlot?.datetime === slot.datetime
                              ? "bg-primary text-primary-foreground"
                              : "bg-emerald-100 text-emerald-700 hover:bg-emerald-200"
                          }`}
                          title={slot.reason}
                        >
                          <div className="flex items-center gap-1">
                            <Sparkles className="w-3 h-3" />
                            <span>{slot.score}%</span>
                          </div>
                        </motion.button>
                      )}
                      {post && (
                        <div className="w-full p-1.5 rounded text-xs bg-blue-100 text-blue-700">
                          <div className="font-medium truncate">{post.title}</div>
                          <div className="text-blue-500">{post.platform}</div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Selected slot info */}
      {selectedSlot && (
        <div className="px-4 py-3 border-t bg-muted/30">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">
                Selected: {format(parseISO(selectedSlot.datetime), "EEEE, MMMM d 'at' h:mm a")}
              </p>
              <p className="text-sm text-muted-foreground">{selectedSlot.reason}</p>
            </div>
            <button
              onClick={() => onAction?.("confirm_schedule", { datetime: selectedSlot.datetime })}
              className="px-4 py-2 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-colors text-sm font-medium"
            >
              Confirm Schedule
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default Calendar;

