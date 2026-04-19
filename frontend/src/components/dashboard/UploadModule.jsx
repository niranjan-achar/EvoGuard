import { GlassCard } from "../ui/GlassCard";
import { StatusBadge } from "../ui/StatusBadge";

export function UploadModule({
  mode,
  onModeChange,
  file,
  onFileSelected,
  onScan,
  uploadProgress,
  isUploading,
  latestResult,
  errorMessage,
}) {
  return (
    <GlassCard className="upload-shell">
      <div className="upload-header">
        <div>
          <p className="panel-kicker">Scan Orchestrator</p>
          <h3 className="panel-title">Analyze Binary</h3>
        </div>
        <StatusBadge label={mode === "static" ? "Static Mode" : "Dynamic Mode"} intent={mode === "static" ? "neutral" : "warn"} />
      </div>

      <div className="upload-actions">
        <div className="mode-switcher" role="tablist" aria-label="Analysis mode">
          <button
            type="button"
            className={`mode-button ${mode === "static" ? "mode-button-active" : ""}`}
            onClick={() => onModeChange("static")}
          >
            Static Analysis
          </button>
          <button
            type="button"
            className={`mode-button ${mode === "dynamic" ? "mode-button-active" : ""}`}
            onClick={() => onModeChange("dynamic")}
          >
            Dynamic Simulation
          </button>
        </div>

        <label className="file-input-wrap" htmlFor="binaryUpload">
          <input
            id="binaryUpload"
            type="file"
            accept=".exe,.dll,.bin,.dat"
            onChange={onFileSelected}
          />
          <span>{file ? file.name : "Choose a binary sample"}</span>
        </label>

        <button type="button" className="scan-button" disabled={!file || isUploading} onClick={onScan}>
          {isUploading ? "Scanning..." : "Start Scan"}
        </button>
      </div>

      <div className="progress-wrap" aria-live="polite">
        <div className="progress-track">
          <div className="progress-value" style={{ width: `${uploadProgress}%` }} />
        </div>
        <p className="progress-text">Upload Progress: {uploadProgress}%</p>
      </div>

      {errorMessage ? <p className="error-text">{errorMessage}</p> : null}

      {latestResult ? (
        <div className="scan-result">
          <div>
            <p className="result-label">SHA-256</p>
            <p className="result-value result-hash">{latestResult.sha256}</p>
          </div>
          <div>
            <p className="result-label">Threat Score</p>
            <p className="result-value">{latestResult.score}</p>
          </div>
          <div>
            <p className="result-label">Verdict</p>
            <p className="result-value">{latestResult.verdict}</p>
          </div>
        </div>
      ) : null}
    </GlassCard>
  );
}
