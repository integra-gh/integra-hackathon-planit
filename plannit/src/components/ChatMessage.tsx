import { Avatar, AvatarFallback } from "./ui/avatar";
import { Bot, User } from "lucide-react";
import { API_BASE_URL } from "../api/urbanPlanner"

interface ChatMessageProps {
  message: string;
  isUser: boolean;
  timestamp: Date;
  mapUrl?: string; // ✅ added this
}

//export const API_BASE_URL = import.meta.env.VITE_API_URL

export function ChatMessage({ message, isUser, timestamp, mapUrl }: ChatMessageProps) {
  return (
    <div className={`px-6 py-6 ${isUser ? "bg-background" : "bg-muted/30"}`}>
      <div className="flex gap-4 max-w-none">
        <Avatar className="h-8 w-8 flex-shrink-0">
          <AvatarFallback className={isUser ? "bg-blue-500 text-white" : "bg-green-600 text-white"}>
            {isUser ? <User className="h-4 w-4" /> : "P"}
          </AvatarFallback>
        </Avatar>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-sm font-medium text-foreground">
              {isUser ? "You" : "Planit"}
            </span>
            <span className="text-xs text-muted-foreground">
              {timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>

          {mapUrl ? (
            <div className="mt-4">
              <iframe
                src={`${API_BASE_URL}/view-map?url=${encodeURIComponent(mapUrl)}`}
                title="Urban Plan Map"
                className="w-full h-full rounded-xl border border-gray-300 shadow-md"
                sandbox="allow-same-origin allow-scripts allow-popups allow-downloads"
                loading="lazy"
              />
              <p className="text-xs text-muted-foreground mt-2">
                🌍 Interactive urban plan visualization (generated dynamically)
              </p>
            </div>
          ) : (
            <div className="text-foreground whitespace-pre-wrap break-words leading-relaxed">
              {message}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
