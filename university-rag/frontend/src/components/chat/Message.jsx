import { useState } from "react";
import ReactMarkdown from "react-markdown";
import { Brain, User, ChevronDown, ChevronUp } from "lucide-react";
import React from "react";

export default function Message({ msg }) {
  const [showSources, setShowSources] = useState(false);
  const isUser = msg.role === "user";

  return (
    <div className={`flex gap-4 ${isUser ? "flex-row-reverse" : ""}`}>
      <div className={`w-8 h-8 rounded-lg flex-shrink-0 flex items-center justify-center mt-1 border ${
        isUser ? "bg-[#FAF9F5] border-[#EBE8E0]" : "bg-[#DA7C56] border-[#C66743]"
      }`}>
        {isUser ? <User className="w-4 h-4 text-[#8C887D]" /> : <Brain className="w-4 h-4 text-white" />}
      </div>
      
      <div className={`max-w-[78%] rounded-2xl px-5 py-4 shadow-sm ${
        isUser ? "bg-[#F3F1EC] text-[#2C2C2C] rounded-tr-sm border border-[#EBE8E0]" 
               : "bg-white text-[#2C2C2C] border border-[#EBE8E0] rounded-tl-sm"
      }`}>
        {msg.loading ? (
          <div className="flex gap-1.5 py-2">
            {[0, 1, 2].map(i => <span key={i} className="w-2 h-2 rounded-full bg-[#DA7C56] opacity-60 animate-bounce" style={{ animationDelay: `${i * 0.15}s` }} />)}
          </div>
        ) : (
          <>
            <div className="prose prose-sm prose-stone max-w-none text-[#2C2C2C]">
              <ReactMarkdown>{msg.content}</ReactMarkdown>
            </div>
            
            {msg.sources?.length > 0 && (
              <div className="mt-3 pt-3 border-t border-[#EBE8E0]">
                <button onClick={() => setShowSources(p => !p)} className="flex items-center gap-1 text-xs text-[#8C887D] hover:text-[#DA7C56] transition-colors font-medium">
                  {showSources ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                  {msg.sources.length} source{msg.sources.length !== 1 ? "s" : ""}
                </button>
                {showSources && (
                  <div className="mt-3 space-y-2">
                    {msg.sources.map((src) => (
                      <div key={src.chunk_id} className="bg-[#FAF9F5] border border-[#EBE8E0] rounded-lg p-3">
                        <p className="text-xs text-[#6B6B6B] font-medium mb-1.5">
                          {src.filename}{src.page ? ` · p.${src.page}` : ""} 
                          <span className="text-[#DA7C56] font-mono ml-2 bg-[#FFF9F5] px-1.5 py-0.5 rounded">{Math.round(src.score * 100)}%</span>
                        </p>
                        <p className="text-xs text-[#8C887D] line-clamp-3 leading-relaxed">{src.text}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}