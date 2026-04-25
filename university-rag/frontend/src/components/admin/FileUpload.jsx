import { Upload, FileText, X } from "lucide-react";
import React from "react";

export default function FileUpload({ file, dragging, setDragging, handleDrop, fileInputRef, handleFile, setFile }) {
  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      onClick={() => fileInputRef.current?.click()}
      className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
        dragging ? "border-[#DA7C56] bg-[#DA7C56]/5"
        : file ? "border-[#EBE8E0] bg-[#F3F1EC]"
        : "border-[#EBE8E0] hover:border-[#DA7C56] bg-[#FAF9F5]"
      }`}
    >
      <input ref={fileInputRef} type="file" accept=".pdf" className="hidden"
        onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])} />
      {file ? (
        <div className="flex items-center justify-center gap-3">
          <FileText className="w-7 h-7 text-[#DA7C56]" />
          <div className="text-left">
            <p className="text-[#2C2C2C] font-medium text-sm">{file.name}</p>
            <p className="text-[#6B6B6B] text-xs">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
          </div>
          <button onClick={(e) => { e.stopPropagation(); setFile(null); }}
            className="ml-2 p-1 text-[#6B6B6B] hover:text-[#2C2C2C]">
            <X className="w-4 h-4" />
          </button>
        </div>
      ) : (
        <>
          <Upload className="w-8 h-8 text-[#8C887D] mx-auto mb-2" />
          <p className="text-[#2C2C2C] font-medium text-sm">Drop PDF here or click to browse</p>
          <p className="text-[#6B6B6B] text-xs mt-1">Max 50 MB</p>
        </>
      )}
    </div>
  );
}