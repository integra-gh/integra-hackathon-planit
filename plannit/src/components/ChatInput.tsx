import { useState } from "react";
import { Button } from "./ui/button";
import { Textarea } from "./ui/textarea";
import { Send } from "lucide-react";

interface ChatInputProps {
  onSendMessage: (message: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSendMessage, disabled }: ChatInputProps) {
  const [message, setMessage] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (message.trim() && !disabled) {
      onSendMessage(message.trim());
      setMessage("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="relative">
      <div className="relative border-4 border-green-600 rounded-full bg-white p-2">
        <input
          type="text"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Let's start planning..."
          className="w-full px-6 py-3 pr-16 bg-transparent border-none outline-none text-lg text-gray-600 placeholder:text-gray-400"
          disabled={disabled}
        />
        <Button 
          type="submit" 
          disabled={!message.trim() || disabled}
          className="absolute right-3 top-1/2 -translate-y-1/2 h-12 w-12 p-0 rounded-full bg-[#3d2817] hover:bg-[#2d1f11]"
        >
          <Send className="h-5 w-5 text-white" />
        </Button>
      </div>
    </form>
  );
}