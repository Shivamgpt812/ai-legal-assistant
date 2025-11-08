import React from "react";
import Chatbot from "./components/Chatbot";
import FileUpload from "./components/FileUpload";

export default function App(){
  return (
    <div className="app">
      <header className="header">
        <h1>AI Legal Assistant — Phase 1</h1>
        <p className="tag">Chatbot • Upload documents • Summarization • Clause extraction</p>
      </header>
      <main className="main">
        <div className="left">
          <Chatbot />
        </div>
        <div className="right">
          <FileUpload />
        </div>
      </main>
    </div>
  );
}
