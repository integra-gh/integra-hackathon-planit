import { useState } from "react";
import { Chat } from "./components/Chat";
import { PlanitWelcome } from "./components/PlanitWelcome";

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [username, setUsername] = useState("");

  const handleLogin = (user: string) => {
    setUsername(user);
    setIsLoggedIn(true);
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setUsername("");
  };

  return (
    <div className="dark h-screen w-full">
      {!isLoggedIn ? (
        <PlanitWelcome onLogin={handleLogin} />
      ) : (
        <Chat user={username}/>
      )}
    </div>
  );
}