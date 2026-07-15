import React, { useRef } from 'react';
import { UploadCloud } from 'lucide-react';

export default function UploadZone({ onUpload }) {
  const fileInput = useRef(null);
  const [language, setLanguage] = React.useState("English");

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) onUpload(file, language);
  };

  const handleChange = (e) => {
    const file = e.target.files[0];
    if (file) onUpload(file, language);
  };

  return (
    <div className="upload-container">
      <div className="upload-hero">
        <h2 className="gradient-text">Analyse Medical Reports & Prescriptions</h2>
        <p>Upload a PDF, image, or text file. Get instant insights and translation — powered by a local AI model.</p>
      </div>
      
      <div className="language-selector" style={{marginBottom: "20px"}}>
        <label style={{marginRight: "10px", color: "var(--text-secondary)"}}>Output Language:</label>
        <select 
          value={language} 
          onChange={(e) => setLanguage(e.target.value)}
          style={{padding: "8px", borderRadius: "5px", background: "var(--bg-1)", color: "white", border: "1px solid var(--border)"}}
        >
          <option value="English">English</option>
          <option value="Spanish">Spanish</option>
          <option value="French">French</option>
          <option value="Hindi">Hindi</option>
          <option value="Arabic">Arabic</option>
        </select>
      </div>

      <div 
        className="upload-dropzone glass"
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        onClick={() => fileInput.current.click()}
      >
        <UploadCloud size={64} className="upload-icon" />
        <h3>Drop your report here</h3>
        <p>or click to browse your files</p>
        <div className="badges">
          <span className="badge">PDF</span>
          <span className="badge">PNG</span>
          <span className="badge">JPG</span>
          <span className="badge">TXT</span>
        </div>
      </div>
      <input type="file" ref={fileInput} hidden accept=".pdf,.png,.jpg,.jpeg,.txt" onChange={handleChange} />
    </div>
  );
}
