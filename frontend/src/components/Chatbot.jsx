import React, { useState, useRef, useEffect } from "react";
import axios from "axios";

export default function Chatbot() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([
    { from: "bot", text: "Hi! I'm your legal assistant. Ask a general legal question (Phase 1 demo)." },
  ]);
  const [isTyping, setIsTyping] = useState(false); 
  const boxRef = useRef();

  useEffect(() => {
    if (boxRef.current) boxRef.current.scrollTop = boxRef.current.scrollHeight;
  }, [messages, isTyping]);

  const send = async () => {
    if (!question.trim()) return;

    const userMsg = { from: "user", text: question };
    setMessages((m) => [...m, userMsg]);
    setQuestion("");
    setIsTyping(true); 

    try {
      const res = await axios.post("https://ai-legal-assistant-5sdu.onrender.com/api/chat/", {
  message: question,
});


      const bot = { from: "bot", text: res.data.reply };
      setMessages((m) => [...m, bot]);
    } catch (e) {
      console.error("Error:", e);
      setMessages((m) => [
        ...m,
        { from: "bot", text: "⚠️ Server error. Make sure backend is running on port 8000." },
      ]);
    } finally {
      setIsTyping(false); // 👈 hide typing after response
    }
  };

  return (
    <div className="card">
      <h3>Chatbot</h3>
      <div className="chatbox" ref={boxRef}>
        {messages.map((m, i) => (
          <div key={i} style={{ marginBottom: 10 }}>
            <b style={{ display: "block" }}>{m.from === "user" ? "You" : "Assistant"}</b>
            <div className="result">{m.text}</div>
          </div>
        ))}

        {/* 👇 Typing animation */}
        {isTyping && (
          <div className="typing">
            <b>Assistant</b>
            <div className="dots">
              <span>.</span>
              <span>.</span>
              <span>.</span>
            </div>
          </div>
        )}
      </div>

      <div className="inputRow">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Type your legal question..."
          onKeyDown={(e) => {
            if (e.key === "Enter") send();
          }}
        />
        <button className="btn" onClick={send}>
          Send
        </button>
      </div>

      {/* 💅 Optional inline styling (you can move this to CSS) */}
      <style>
        {`
          .typing {
            display: flex;
            align-items: center;
            gap: 5px;
            margin-top: 5px;
          }
          .dots span {
            animation: blink 1.4s infinite;
            font-weight: bold;
            font-size: 20px;
          }
          .dots span:nth-child(2) {
            animation-delay: 0.2s;
          }
          .dots span:nth-child(3) {
            animation-delay: 0.4s;
          }
          @keyframes blink {
            0%, 20% { opacity: 0; }
            50% { opacity: 1; }
            100% { opacity: 0; }
          }
        `}
      </style>
    </div>
  );
}
