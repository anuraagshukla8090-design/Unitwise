import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Brain, Mail, Lock, ArrowRight, ShieldAlert } from "lucide-react";
import { signIn } from "../lib/auth";


export default function HomePage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();

    const { error } = await signIn(email, password);

    if (error) {
      alert(error.message);
    } else {
      navigate("/chat");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6] px-4">
      <div className="w-full max-w-md p-4">
        <div className="flex flex-col items-center mb-10">
          <div className="w-12 h-12 bg-[#E6E4E0] rounded-xl flex items-center justify-center mb-6">
            <Brain className="w-6 h-6" />
          </div>
          <h1 className="text-3xl font-serif mb-2">Welcome to UniRAG</h1>
          <p className="text-[#6b6b67] text-sm">Login to continue</p>
        </div>

        <form onSubmit={handleLogin} className="space-y-6">
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full border p-3 rounded"
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full border p-3 rounded"
          />

          <button className="w-full bg-black text-white p-3 rounded">
            Login
          </button>

          <Link to="/admin">
  <button className="w-full mt-3 bg-[#F3F1EC] text-[#2C2C2C] border border-[#EBE8E0] p-2 rounded-lg hover:bg-[#EAE7DF] transition">
    ⚙ Admin Upload Panel
  </button>
</Link>
        </form>

        <p className="text-center mt-4">
          <Link to="/signup">Create account</Link>
        </p>
      </div>
    </div>
  );
}