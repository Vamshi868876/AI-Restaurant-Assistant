'use client';
import { useState } from 'react';

export default function Home() {
  const [messages, setMessages] = useState([
    { text: "Namaste! Bawarchi Express me aapka swagat hai! Table book karna hai ya menu dekhna?", sender: "bot" }
  ]);
  const [input, setInput] = useState("");

  const send = async () => {
    if (!input.trim()) return;
    setMessages([...messages, { text: input, sender: "user" }]);
    const res = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: input })
    });
    const data = await res.json();
    setMessages(prev => [...prev, { text: data.reply, sender: "bot" }]);
    setInput("");
  };

  return (
    <div className="min-h-screen bg-orange-50 flex items-center justify-center p-4">
      <div className="w-full max-w-2xl bg-white rounded-2xl shadow-2xl">
        <div className="bg-orange-600 text-white text-2xl font-bold p-6 rounded-t-2xl text-center">
          Bawarchi Express - SmartEats AI
        </div>
        <div className="h-96 overflow-y-auto p-6 space-y-4">
          {messages.map((m, i) => (
            <div key={i} className={m.sender === "user" ? "text-right" : "text-left"}>
              <span className={`inline-block px-6 py-3 rounded-2xl max-w-xs ${m.sender === "user" ? "bg-blue-600 text-white" : "bg-gray-200"}`}>
                {m.text}
              </span>
            </div>
          ))}
        </div>
        <div className="p-4 border-t flex gap-2">
          <input
            value={input} onChange={e => setInput(e.target.value)}
            onKeyPress={e => e.key === 'Enter' && send()}
            placeholder="Type your message..."
            className="flex-1 px-4 py-3 border rounded-full text-lg"
          />
          <button onClick={send} className="bg-orange-600 text-white px-8 py-3 rounded-full font-bold">
            Send
          </button>
        </div>
      </div>
    </div>
  );
}