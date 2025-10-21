import { useState } from "react";
import { Avatar, AvatarFallback } from "./ui/avatar";
import { Bot, User, Maximize2, XCircle } from "lucide-react";
import { API_BASE_URL } from "../api/urbanPlanner";

interface ChatMessageProps {
  message: string;
  isUser: boolean;
  timestamp: Date;
  mapUrl?: string; // ✅ added this
}

export function ChatMessage({ message, isUser, timestamp, mapUrl }: ChatMessageProps) {
  const [isMapExpanded, setIsMapExpanded] = useState(false);

  return (
    <>
      <div className={`px-6 py-6 ${isUser ? "bg-background" : "bg-muted/30"}`}>
        <div className="flex gap-4 max-w-none">
          <Avatar className="h-8 w-8 flex-shrink-0">
            <AvatarFallback className={isUser ? "bg-sidebar text-white" : "bg-green-600 text-white"}>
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
              <div className="mt-4 mb-12">
                <div className="relative h-50vh group">
                  <iframe
                    src={`${API_BASE_URL}/view-map?url=${encodeURIComponent(mapUrl)}`}
                    title="Urban Plan Map"
                    className="w-full h-full rounded-xl border border-gray-300 shadow-md"
                    sandbox="allow-same-origin allow-scripts allow-popups allow-downloads"
                    loading="lazy"
                  />
                  {/* Enhanced Expand button */}
                  <button
                    onClick={() => setIsMapExpanded(true)}
                    className="absolute top-4 right-4 bg-sidebar hover:bg-sidebar-accent text-white rounded-xs shadow-2xl transition-all duration-200 hover:scale-110 backdrop-blur-sm z-10 flex items-center gap-2"
                    title="Expand to fullscreen"
                  >
                    <Maximize2 className="h-5 w-5" />
                    <span className="text-sm font-medium hidden group-hover:inline">Expand</span>
                  </button>
                </div>
                <p className="text-xs text-muted-foreground mt-2 flex items-center gap-1">
                  <span className="text-base">🌍</span>
                  Interactive urban plan visualization (generated dynamically)
                </p>
              </div>
            ) : null}
            
            <div className="text-foreground whitespace-pre-wrap break-words leading-relaxed">
              {message}
            </div>
          </div>
        </div>
      </div>

      {/* Fullscreen Map Popup */}
      {isMapExpanded && mapUrl && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="relative w-full h-full max-w-7xl max-h-95vh bg-background rounded-xl shadow-2xl overflow-hidden">
            {/* Header - Right aligned */}
            <div className="absolute top-0 left-0 right-0 pb-5 z-10 flex items-center justify-end p-4 bg-background/95 border-b border-border">
              <div className="flex items-center gap-3">
                <h3 className="text-lg font-semibold text-foreground">Urban Plan Map</h3>
                <button
                  onClick={() => setIsMapExpanded(false)}
                  className="p-2 hover:bg-orange-500 rounded-lg transition-all duration-200 hover:scale-105 group"
                  title="Close"
                >
                  <XCircle className="h-6 w-6 text-close-button-foreground transition-colors" />
                </button>
              </div>
            </div>

            {/* Map */}
            <div className="w-full h-full">
              <iframe
                src={`${API_BASE_URL}/view-map?url=${encodeURIComponent(mapUrl)}`}
                title="Urban Plan Map - Fullscreen"
                className="w-full h-full"
                sandbox="allow-same-origin allow-scripts allow-popups allow-downloads"
              />
            </div>
          </div>
        </div>
      )}
    </>
  );
}