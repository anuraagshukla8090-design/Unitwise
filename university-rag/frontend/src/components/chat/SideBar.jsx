import React from "react";
export default function Sidebar({
  onNewChat,
  conversations,
  onSelectChat,
  year,
  setYear,
  semester,
  setSemester,
  subject,
  setSubject,
  unit,
  setUnit,
  subjects,
  units,
  handleReset,
  isReady
}) {
  return (
    <div className="w-72 h-screen flex flex-col bg-[#F9F9F7] border-r border-gray-200">

      {/* 🔥 HEADER */}
      <div className="p-4 border-b border-gray-200">
        <button
          onClick={() => onNewChat && onNewChat()}
          className="w-full bg-black text-white py-2 rounded-lg hover:opacity-90 transition"
        >
          + New Chat
        </button>
      </div>

      {/* 🔥 CHAT LIST */}
      <div className="flex-1 overflow-y-auto px-3 py-2 space-y-1">
        {conversations?.length === 0 && (
          <div className="text-gray-500 text-sm text-center mt-6">
            No chats yet
          </div>
        )}

        {conversations?.map((c) => (
          <div
            key={c.id}
            onClick={() => onSelectChat && onSelectChat(c.id)}
            className="px-3 py-2 rounded-lg cursor-pointer text-sm text-gray-800 hover:bg-gray-200 transition truncate"
          >
            {c.title || "New Chat"}
          </div>
        ))}
      </div>

      {/* 🔥 CONTROLS */}
      <div className="border-t border-gray-200 p-4 space-y-5 overflow-y-auto max-h-[45%] bg-white">

        {/* RESET */}
        <div
          onClick={handleReset}
          className="text-sm text-gray-600 cursor-pointer hover:text-black transition"
        >
          🔄 Reset all
        </div>

        {/* YEAR */}
        <div>
          <p className="text-xs font-semibold text-gray-700 mb-2">YEAR</p>
          <div className="grid grid-cols-3 gap-2">
            {["Y1","Y2","Y3","Y4","Y5","Y6"].map((y) => (
              <button
                key={y}
                onClick={() => setYear(y)}
                className={`py-1 rounded-md border text-sm transition ${
                  year === y
                    ? "bg-black text-white"
                    : "bg-white text-gray-800 border-gray-300 hover:bg-gray-100"
                }`}
              >
                {y}
              </button>
            ))}
          </div>
        </div>

        {/* SEMESTER */}
        <div>
          <p className="text-xs font-semibold text-gray-700 mb-2">SEMESTER</p>
          <div className="flex gap-2">
            {["1","2"].map((s) => (
              <button
                key={s}
                onClick={() => setSemester(s)}
                className={`flex-1 py-1 rounded-md border text-sm ${
                  semester === s
                    ? "bg-black text-white"
                    : "bg-white text-gray-800 border-gray-300 hover:bg-gray-100"
                }`}
              >
                Sem {s}
              </button>
            ))}
          </div>
        </div>

        {/* SUBJECT */}
        <div>
          <p className="text-xs font-semibold text-gray-700 mb-2">SUBJECT</p>

          {subjects?.length === 0 ? (
            <p className="text-gray-500 text-sm">No subjects</p>
          ) : (
            subjects.map((s) => (
              <div
                key={s}
                onClick={() => setSubject(s)}
                className={`text-sm cursor-pointer px-2 py-1 rounded ${
                  subject === s
                    ? "bg-black text-white"
                    : "text-gray-800 hover:bg-gray-100"
                }`}
              >
                {s}
              </div>
            ))
          )}
        </div>

        {/* UNIT */}
        <div>
          <p className="text-xs font-semibold text-gray-700 mb-2">UNIT</p>

          {units?.length === 0 ? (
            <p className="text-gray-500 text-sm">No units</p>
          ) : (
            units.map((u) => (
              <div
                key={u}
                onClick={() => setUnit(u)}
                className={`text-sm cursor-pointer px-2 py-1 rounded ${
                  unit === u
                    ? "bg-black text-white"
                    : "text-gray-800 hover:bg-gray-100"
                }`}
              >
                {u}
              </div>
            ))
          )}
        </div>

      </div>
    </div>
  );
}