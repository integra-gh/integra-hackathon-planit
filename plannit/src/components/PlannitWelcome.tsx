import { Button } from "./ui/button";
import { useState } from "react";
import { 
  Send,
  Globe
} from "lucide-react";

interface PlannitWelcomeProps {
  onSendMessage: (message: string) => void;
  userName?: string;
}

export function PlannitWelcome({ onSendMessage, userName = "Esmondrio" }: PlannitWelcomeProps) {
  const [inputValue, setInputValue] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputValue.trim()) {
      onSendMessage(inputValue.trim());
      setInputValue("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Trial notification */}
      <div className="flex justify-center p-4">
        <div className="text-sm text-muted-foreground">
          Your plan ends in 0 days. <span className="text-blue-400 hover:underline cursor-pointer">Resubscribe</span>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 flex flex-col items-center justify-center px-8 max-w-3xl mx-auto w-full">
        {/* Welcome message */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center gap-3 mb-4">
            <h1 className="text-6xl text-[#3d2817]">Planit</h1>
            <Globe className="h-16 w-16 text-blue-500 animate-spin" style={{ animationDuration: '3s' }} />
          </div>
          <p className="text-3xl text-[#3d2817] mt-4">The GenAI Urban Planner</p>
        </div>

        {/* Input area */}
        <div className="w-full max-w-2xl">
          <form onSubmit={handleSubmit} className="relative mb-6">
            <div className="relative border-4 border-green-600 rounded-full bg-white p-2">
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Let's start planning..."
                className="w-full px-6 py-3 pr-16 bg-transparent border-none outline-none text-lg text-gray-600 placeholder:text-gray-400"
              />
              <Button
                type="submit"
                className="absolute right-3 top-1/2 -translate-y-1/2 h-12 w-12 p-0 rounded-full bg-[#3d2817] hover:bg-[#2d1f11]"
                disabled={!inputValue.trim()}
              >
                <Send className="h-5 w-5 text-white" />
              </Button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}