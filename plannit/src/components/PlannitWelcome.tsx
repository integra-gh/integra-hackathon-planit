import React, { useState } from "react";
import { Globe, ArrowRight, User, Lock } from "lucide-react";
import { plannitLogin } from "../api/urbanPlanner";

// --- Custom UI Components (Styling simplified and updated) ---

interface CustomLabelProps extends React.LabelHTMLAttributes<HTMLLabelElement> {
  children: React.ReactNode;
}

const CustomLabel: React.FC<CustomLabelProps> = ({ children, className, ...props }) => {
  return (
    <label
      className={`text-sm font-medium text-gray-700 block mb-1 ${className || ''}`}
      {...props}
    >
      {children}
    </label>
  );
};

interface CustomInputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  icon: React.ReactNode;
}

const CustomInput: React.FC<CustomInputProps> = ({ icon, className, ...props }) => {
  const [isFocused, setIsFocused] = useState(false);

  return (
    <div className="relative">
      <div className="absolute inset-y-0 left-0 flex items-center pl-4 pointer-events-none text-gray-400">
        {icon}
      </div>
      <input
        onFocus={() => setIsFocused(true)}
        onBlur={() => setIsFocused(false)}
        className={`w-full h-12 pl-12 pr-4 border rounded-lg bg-white transition-all duration-200 text-gray-800
          focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500
          ${isFocused ? 'border-blue-500 shadow-md-light' : 'border-gray-300 hover:border-gray-400'}
          ${className || ''}`
        }
        {...props}
      />
    </div>
  );
};

interface CustomButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  children: React.ReactNode;
}

const CustomButton: React.FC<CustomButtonProps> = ({ children, className, ...props }) => {
  return (
    <button
      className={`w-full flex items-center justify-center h-12 px-4 py-2 text-base font-semibold rounded-lg shadow-md
        bg-blue-500 text-white
        hover:bg-blue-600 active:bg-blue-700
        transition-colors duration-200 ease-in-out
        disabled:bg-gray-400 disabled:shadow-none
        ${className || ''}`
      }
      {...props}
    >
      {children}
    </button>
  );
};

// --- Main Component ---

interface PlannitWelcomeProps {
  onLogin: (username: string) => void;
}

export function PlannitWelcome({ onLogin }: PlannitWelcomeProps) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  // Ensure you handle the function as 'async'
const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (username && password) {
      try {
        const auth = await plannitLogin(username, password);
        console.log("Login successful! id token:", auth.id_token);
        onLogin(username); 

      } catch (error) {
        // 4. Handle failed login attempts (e.g., show an error message to the user)
        console.error("Login Error:", error);
        alert("Login failed. Please check your username and password.");
      }
    }
  };

  return (
    <div className="flex h-svh min-h-svh antialiased">
      {/* Welcome Panel (Left Side - Desktop Only) */}
      <div className="hidden md:flex md:w-1/2 lg:w-3/5 xl:w-2/3 bg-blue-500 p-12 relative items-center justify-center overflow-hidden">
        
        {/* Abstract Background Cityscape/Map Graphic */}
        <div className="absolute inset-0 bg-pattern-city opacity-20"></div>

        <div className="relative z-10 text-white max-w-lg animate-fade-in mx-12">
          <div className="flex items-center space-x-4 mb-6">
            <Globe className="h-12 w-12 text-white/90" />
            <h1 className="text-5xl font-extrabold text-white">
                Plannit
            </h1>
          </div>
          <h1 className="text-4xl lg:text-5xl font-extrabold mb-4 leading-tight">
            Plan Better, Build Smarter.
          </h1>
          <p className="text-xl font-light text-white/90">
            Plannit is your AI-powered partner for urban planning and development analysis. Sign in to start building a brighter future.
          </p>
        </div>
      </div>

      {/* Login Form (Right Side) */}
      <div className="flex-1 flex items-center justify-center p-8 sm:p-12 md:p-16 bg-gray-50 md:w-1/2 lg:w-2/5 xl:w-1/3">
        <div className="w-full max-w-sm">
          <div className="text-center mb-10">
            <h2 className="text-3xl font-bold text-gray-900 animate-slide-up-1">
              Welcome
            </h2>
            <p className="text-gray-500 mt-2 animate-slide-up-2">
              Sign in to continue to Plannit
            </p>
          </div>
          <br/><br/>
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="animate-slide-up-3">
              <CustomLabel htmlFor="username">Username</CustomLabel>
              <CustomInput
                id="username"
                type="text"
                placeholder="Enter your Username"
                icon={<User className="h-5 w-5" />}
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </div>

            <div className="animate-slide-up-4">
              <CustomLabel htmlFor="password">Password</CustomLabel>
              <CustomInput
                id="password"
                type="password"
                placeholder="••••••••"
                icon={<Lock className="h-5 w-5" />}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
            <br/>
            <div className="animate-slide-up-4">
              <CustomButton type="submit">
                Sign In
                <ArrowRight className="ml-2 h-5 w-5 transition-transform group-hover:translate-x-1" />
              </CustomButton>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}