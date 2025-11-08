import React, {useState} from "react";
import axios from "axios";

export default function FileUpload(){
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const submit = async ()=>{
    if(!file) return alert("Choose a file first (plain text, .txt works best for demo).");
    const fd = new FormData();
    fd.append("file", file);
    try{
      setLoading(true);
      const res = await axios.post("https://ai-legal-assistant-5sdu.onrender.com/api/upload/", fd, {
  headers: { "Content-Type": "multipart/form-data" },
});

      setResult(res.data);
    }catch(e){
      alert("Upload failed. Is backend running?");
    }finally{
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h3>Upload Document</h3>
      <p className="small">Upload a legal document (txt/pdf/docx). For demo, plain text (.txt) gives best instant results.</p>
      <input type="file" onChange={e=>setFile(e.target.files[0])} />
      <div style={{marginTop:12}}>
        <button className="btn" onClick={submit} disabled={loading}>{loading ? "Processing..." : "Upload & Analyze"}</button>
      </div>

      {result && (
        <div style={{marginTop:12}}>
          <div className="fileItem"><b>Filename:</b> {result.filename}</div>
          <div className="fileItem"><b>Summary:</b><div style={{marginTop:6}}>{result.summary}</div></div>
          <div className="fileItem"><b>Clauses:</b><pre style={{whiteSpace:"pre-wrap"}}>{JSON.stringify(result.clauses, null, 2)}</pre></div>
          <div className="fileItem"><b>Entities:</b><pre style={{whiteSpace:"pre-wrap"}}>{JSON.stringify(result.entities, null, 2)}</pre></div>
        </div>
      )}
    </div>
  );
}
