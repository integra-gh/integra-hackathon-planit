import { useState, useEffect, useRef } from "react";
import { ChatMessage } from "./ChatMessage";
import { ChatInput } from "./ChatInput";
import { TypingIndicator } from "./TypingIndicator";
import { ScrollArea } from "./ui/scroll-area";
import { fetchUrbanPlannerResponse } from "../api/urbanPlanner";

export interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  mapUrl?: string;
}

export interface Chat {
  id: string;
  title: string;
  messages: Message[];
  createdAt: Date;
  updatedAt: Date;
}

interface ChatContainerProps {
  currentChat: Chat | null;
  onUpdateChat: (chat: Chat) => void;
  onNewChat: () => void; // ✅ add this
}

// Mock AI responses for demonstration
const mockResponses = [
  "I'd be happy to help you with that. Let me break this down for you...",
  "That's an interesting question! Based on what you've shared, I think the best approach would be...",
  "I understand your concern. Here's what I would recommend...",
  "Great question! Let me provide you with a comprehensive answer...",
  "I can definitely help with that. Here's my analysis and suggestions...",
  "Thank you for the details. Based on this information, here's what I think...",
  "That's a thoughtful approach. Let me expand on that idea...",
  "I see what you're looking for. Here's how I would tackle this...",
];

export function ChatContainer({ currentChat, onUpdateChat, onNewChat }: ChatContainerProps) {
  const [isTyping, setIsTyping] = useState(false);
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    // Try to find the Radix viewport element
    if (scrollAreaRef.current) {
      const viewport = scrollAreaRef.current.querySelector('[data-radix-scroll-area-viewport]') as HTMLElement;
      if (viewport) {
        viewport.scrollTop = viewport.scrollHeight;
      }
    }
    // Fallback: scroll the messages end ref into view
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    // Automatically scroll to bottom whenever messages change
    const timer = setTimeout(() => {
      scrollToBottom();
    }, 100);
    return () => clearTimeout(timer);
  }, [currentChat?.messages]);

  useEffect(() => {
    // Also scroll when typing indicator appears/disappears
    const timer = setTimeout(() => {
      scrollToBottom();
    }, 100);
    return () => clearTimeout(timer);
  }, [isTyping]);

  const handleSendMessage = async (messageText: string) => {
    if (!currentChat) {
      onNewChat();
      return;
    }
    
    const userMessage: Message = {
      id: Date.now().toString(),
      text: messageText,
      isUser: true,
      timestamp: new Date(),
    };
  
    const updatedChat: Chat = {
      ...currentChat,
      messages: [...currentChat.messages, userMessage],
      updatedAt: new Date(),
    };
    onUpdateChat(updatedChat);
    setIsTyping(true);
  
    const loadingLogs = [
      "🗺️ Generating base map of the selected region...",
      "🌿 Analyzing topography and eco-zones...",
      "🏗️ Designing suburban layout with infrastructure...",
      "☀️ Integrating sustainability and climate adaptation...",
      "✨ Finalizing urban district visualization...",
    ];
  
    let logIndex = 0;
    const logUpdate =() =>{
      if (logIndex < loadingLogs.length) {
        const cumulativeLogs = loadingLogs.slice(0, logIndex + 1);
        const combinedLogText = cumulativeLogs.join('\n');
        const logMsg: Message = {
          id: (Date.now() + logIndex).toString(),
          text: combinedLogText,
          isUser: false,
          timestamp: new Date(),
        };
        onUpdateChat({
          ...updatedChat,
          messages: [...updatedChat.messages, logMsg],
        });
        logIndex++;
      }
    }
    /*
    const logInterval = setInterval(() => {
      if (logIndex < loadingLogs.length) {
        const logMsg: Message = {
          id: (Date.now() + logIndex).toString(),
          text: loadingLogs[logIndex],
          isUser: false,
          timestamp: new Date(),
        };
        onUpdateChat({
          ...updatedChat,
          messages: [...updatedChat.messages, logMsg],
        });
        logIndex++;
      }
    }, 108000);
    */
    logUpdate();
    const logInterval = setInterval(logUpdate, 70000);
    try {
      const response = await fetchUrbanPlannerResponse(messageText, currentChat.id);
      clearInterval(logInterval);
  
      // Add assistant summary
      const summaryMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: response.final_text ? response.final_text : "",
        mapUrl: response.final_map_url ? response.final_map_url : "",
        isUser: false,
        timestamp: new Date(),
      };
      
      /*
      // Add embedded interactive map
      const mapMessage: Message = {
        id: (Date.now() + 2).toString(),
        text: "",
        isUser: false,
        timestamp: new Date(),
        mapUrl: response.final_map_url,
      };
      */
      const finalChat: Chat = {
        ...updatedChat,
        messages: [...updatedChat.messages, summaryMessage],
        updatedAt: new Date(),
      };
      onUpdateChat(finalChat);
    } catch (error) {
      clearInterval(logInterval);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: "⚠️ Error generating urban plan. Please try again later.",
        isUser: false,
        timestamp: new Date(),
      };
      onUpdateChat({
        ...updatedChat,
        messages: [...updatedChat.messages, errorMessage],
      });
    } finally {
      setIsTyping(false);
    }
  };  

  if (!currentChat) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-center p-8">
        <div className="max-w-md">
          <h2 className="text-xl mb-4 text-foreground">Welcome to Planit</h2>
          <p className="text-muted-foreground mb-6">
            Start a new conversation from the sidebar to begin.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full bg-background overflow-hidden">
      {/* Messages - ScrollArea with proper height */}
      <div className="flex-1 overflow-hidden">
        <ScrollArea ref={scrollAreaRef} className="h-full">
          <div className="max-w-5xl mx-auto p-6">
            <div>
              {currentChat.messages.map((message) => (
                <ChatMessage
                  key={message.id}
                  message={message.text}
                  isUser={message.isUser}
                  timestamp={message.timestamp}
                  mapUrl={message.mapUrl}
                />
              ))}
              {/* isTyping && <TypingIndicator />*/}
              {/* Invisible element at the end to scroll to */}
              <div ref={messagesEndRef} />
            </div>
          </div>
        </ScrollArea>
      </div>

      <div className="flex-shrink-0 p-4 border-t border-border bg-background">
        <div className="max-w-3xl mx-auto">
          <ChatInput onSendMessage={handleSendMessage} disabled={isTyping} />
        </div>
      </div>
    </div>
  );
}