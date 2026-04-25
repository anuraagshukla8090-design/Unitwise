import { useState, useEffect, useRef } from "react";
import { Send, Loader2 } from "lucide-react";
import Sidebar from "../components/chat/SideBar";
import Message from "../components/chat/Message";
import { getUser } from "../lib/auth";
import React from "react";
import {
  createConversation,
  saveMessage,
  getConversations,
  getMessages,
  updateTitle
} from "../lib/chat";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function ChatPage() {
  const [user, setUser] = useState(null);
  const [conversationId, setConversationId] = useState(null);
  const [conversations, setConversations] = useState([]);

  const [year, setYear] = useState(null);
  const [semester, setSemester] = useState(null);
  const [subject, setSubject] = useState(null);
  const [unit, setUnit] = useState(null);

  const [subjects, setSubjects] = useState([]);
  const [units, setUnits] = useState([]);

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const bottomRef = useRef(null);
  const isReady = year && semester && subject && unit;

  // INIT
  useEffect(() => {
    const init = async () => {
      const u = await getUser();
      if (!u) {
        window.location.href = "/";
        return;
      }

      setUser(u);

      const { data: convos } = await getConversations();
      setConversations(convos || []);

      if (convos && convos.length > 0) {
        const first = convos[0];
        setConversationId(first.id);

        const { data: msgs } = await getMessages(first.id);
        setMessages(msgs || []);
      } else {
        const { data } = await createConversation(u.id);
        setConversationId(data.id);
      }
    };

    init();
  }, []);

  // SUBJECTS
  useEffect(() => {
    if (!year || !semester) return;

   fetch(`${API}/api/v1/nav/subjects?year=${year.replace("Y","")}&semester=${semester}`)
      .then((r) => r.json())
      .then((d) => setSubjects(d.subjects || []));
  }, [year, semester]);

  // UNITS
  useEffect(() => {
    if (!subject) return;

    fetch(`${API}/api/v1/nav/units?year=${year.replace("Y","")}&semester=${semester}&subject=${subject}`)
      .then((r) => r.json())
      .then((d) => setUnits(d.units || []));
  }, [subject]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // NEW CHAT
  const handleNewChat = async () => {
    const { data } = await createConversation(user.id);
    setConversationId(data.id);
    setMessages([]);

    const { data: convos } = await getConversations();
    setConversations(convos);
  };

  // LOAD CHAT
  const loadConversation = async (id) => {
    setConversationId(id);

    const { data } = await getMessages(id);
    setMessages(data || []);
  };

  // SEND MESSAGE
  const handleSend = async () => {
    if (!input.trim() || !isReady || loading) return;

    const question = input.trim();
    setInput("");

    setMessages((prev) => [...prev, { role: "user", content: question }]);
    await saveMessage(conversationId, "user", question);

    if (messages.length === 0) {
      await updateTitle(conversationId, question.slice(0, 30));
    }

    setLoading(true);

    const res = await fetch(`${API}/api/v1/chat/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
       year: year.replace("Y",""),
        semester,
        subject,
        unit,
        question,
        user_id: user.id,
        conversation_id: conversationId
      })
    });

    const data = await res.json();

    setMessages((prev) => [...prev, { role: "assistant", content: data.answer }]);
    await saveMessage(conversationId, "assistant", data.answer);

    setLoading(false);
  };

  return (
    <div className="h-screen flex bg-gray-100">
      <Sidebar
        conversations={conversations}
        onNewChat={handleNewChat}
        onSelectChat={loadConversation}

        year={year}
        setYear={setYear}
        semester={semester}
        setSemester={setSemester}
        subject={subject}
        setSubject={setSubject}
        unit={unit}
        setUnit={setUnit}
        subjects={subjects}
        units={units}
        isReady={isReady}
      />

      <div className="flex-1 flex flex-col bg-white">
        <div className="flex-1 overflow-y-auto p-4">
          {messages.length === 0 ? (
            <div className="text-center text-gray-400 mt-20">
              Start chatting 👈
            </div>
          ) : (
            messages.map((m, i) => <Message key={i} msg={m} />)
          )}
          <div ref={bottomRef} />
        </div>

        <div className="p-4 border-t flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            className="flex-1 border p-2 rounded"
          />

          <button onClick={handleSend} className="bg-black text-white px-4 rounded">
            {loading ? <Loader2 className="animate-spin" /> : <Send />}
          </button>
        </div>
      </div>
    </div>
  );
}