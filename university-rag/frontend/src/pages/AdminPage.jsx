import { useState, useRef } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, CheckCircle, Loader2, Shield, Upload } from "lucide-react";
import FileUpload from "../components/admin/FileUpload";
import React from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const YEARS = [1, 2, 3, 4, 5, 6];

export default function AdminPage() {
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [year, setYear] = useState("");
  const [semester, setSemester] = useState("");
  const [subject, setSubject] = useState("");
  const [unit, setUnit] = useState("");
  const [description, setDescription] = useState("");
  const [adminKey, setAdminKey] = useState(import.meta.env.VITE_ADMIN_KEY || "");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const fileInputRef = useRef(null);

  const handleFile = (f) => {
    if (!f.name.toLowerCase().endsWith(".pdf")) { setError("Only PDF files accepted"); return; }
    if (f.size > 50 * 1024 * 1024) { setError("File must be under 50 MB"); return; }
    setFile(f); setError(""); setResult(null);
  };

  const handleDrop = (e) => {
    e.preventDefault(); setDragging(false);
    if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]);
  };

  const handleSubmit = async () => {
    if (!file || !year || !semester || !subject || !unit || !adminKey) {
      setError("Please fill in all required fields and select a PDF"); return;
    }
    setLoading(true); setError(""); setResult(null);

    const fd = new FormData();
    fd.append("file", file); fd.append("year", year); fd.append("semester", semester);
    fd.append("subject", subject); fd.append("unit", unit);
    if (description) fd.append("description", description);

    try {
      const res = await fetch(`${API}/api/v1/admin/upload`, {
        method: "POST", headers: { "X-Admin-Key": adminKey }, body: fd,
      });
      if (!res.ok) throw new Error((await res.json()).detail || "Upload failed");
      
      setResult(await res.json());
      setFile(null); setSubject(""); setUnit(""); setDescription("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const inputClass = "w-full bg-[#FAF9F5] border border-[#EBE8E0] text-[#2C2C2C] text-sm rounded-lg px-3 py-2 outline-none focus:border-[#DA7C56] placeholder-[#A39E93] transition-colors";
  const labelClass = "block text-xs text-[#6B6B6B] mb-1.5 uppercase tracking-wide font-medium";

  return (
    <div className="min-h-screen bg-[#F3F1EC] text-[#2C2C2C]">
      <div className="flex items-center gap-3 px-6 py-4 border-b border-[#EBE8E0] bg-white">
        <Link to="/" className="p-1.5 rounded-lg hover:bg-[#FAF9F5] text-[#6B6B6B] hover:text-[#2C2C2C] transition-colors">
          <ArrowLeft className="w-4 h-4" />
        </Link>
        <Shield className="w-5 h-5 text-[#DA7C56]" />
        <span className="font-semibold text-[#2C2C2C]">Admin — Upload Course Materials</span>
      </div>

      <div className="max-w-xl mx-auto px-6 py-10 space-y-5">
        <div className="bg-white p-6 rounded-2xl border border-[#EBE8E0] shadow-sm space-y-5">
          <FileUpload 
            file={file} setFile={setFile} dragging={dragging} setDragging={setDragging}
            handleDrop={handleDrop} handleFile={handleFile} fileInputRef={fileInputRef}
          />

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className={labelClass}>Year *</label>
              <select value={year} onChange={(e) => setYear(e.target.value)} className={inputClass}>
                <option value="">Select</option>
                {YEARS.map((y) => <option key={y} value={y}>Year {y}</option>)}
              </select>
            </div>
            <div>
              <label className={labelClass}>Semester *</label>
              <select value={semester} onChange={(e) => setSemester(e.target.value)} className={inputClass}>
                <option value="">Select</option>
                <option value="1">Semester 1</option>
                <option value="2">Semester 2</option>
              </select>
            </div>
          </div>

          <div>
            <label className={labelClass}>Subject *</label>
            <input type="text" value={subject} onChange={(e) => setSubject(e.target.value)}
              placeholder="e.g. Data Structures and Algorithms" className={inputClass} />
          </div>

          <div>
            <label className={labelClass}>Unit *</label>
            <input type="text" value={unit} onChange={(e) => setUnit(e.target.value)}
              placeholder="e.g. Unit 3 – Trees and Graphs" className={inputClass} />
          </div>

          <div>
            <label className={labelClass}>Description (optional)</label>
            <textarea rows={2} value={description} onChange={(e) => setDescription(e.target.value)}
              placeholder="Brief description of this document…" className={`${inputClass} resize-none`} />
          </div>

          <div>
            <label className={labelClass}>Admin Key *</label>
            <input type="password" value={adminKey} onChange={(e) => setAdminKey(e.target.value)}
              placeholder="Your admin secret key" className={inputClass} />
          </div>

          {error && (
            <div className="bg-[#FFF5F5] border border-[#FFE0E0] text-[#C92A2A] text-sm rounded-xl px-4 py-3">
              {error}
            </div>
          )}

          <button onClick={handleSubmit} disabled={loading}
            className="w-full flex items-center justify-center gap-2 bg-[#DA7C56] hover:bg-[#C66743] disabled:bg-[#EBE8E0] disabled:text-[#8C887D] text-white font-medium py-3 rounded-xl transition-colors">
            {loading ? <><Loader2 className="w-4 h-4 animate-spin" /> Uploading…</> : <><Upload className="w-4 h-4" /> Upload & Index</>}
          </button>

          {result && (
            <div className="bg-[#F4FCE3] border border-[#D8F5A2] rounded-xl p-4">
              <div className="flex items-center gap-2 mb-2">
                <CheckCircle className="w-5 h-5 text-[#5C940D]" />
                <span className="text-[#2B8A3E] font-semibold">Upload successful!</span>
              </div>
              <p className="text-sm text-[#5C940D]">📄 {result.filename}</p>
              <p className="text-sm text-[#5C940D]">🔢 {result.chunks_stored} chunks indexed</p>
              <p className="text-xs text-[#82C91E] mt-1 font-mono">ID: {result.document_id}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}