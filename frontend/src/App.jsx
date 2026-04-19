import { useEffect } from "react";

import { EvolutionChart } from "./components/dashboard/EvolutionChart.jsx";
import { StatsGrid } from "./components/dashboard/StatsGrid.jsx";
import { ThreatActivity } from "./components/dashboard/ThreatActivity.jsx";
import { UploadModule } from "./components/dashboard/UploadModule.jsx";
import { Sidebar } from "./components/layout/Sidebar.jsx";
import { TopBar } from "./components/layout/TopBar.jsx";
import { useAegisDashboard } from "./hooks/useAegisDashboard.js";

export default function App() {
  const {
    activeSection,
    setActiveSection,
    mode,
    setMode,
    selectedFile,
    setSelectedFile,
    uploadProgress,
    isUploading,
    runScan,
    latestResult,
    errorMessage,
    events,
    evolutionData,
    stats,
    modelReady,
    syncModelStatus,
  } = useAegisDashboard();

  useEffect(() => {
    syncModelStatus();
  }, [syncModelStatus]);

  function handleFileSelection(event) {
    const file = event.target.files?.[0] || null;
    setSelectedFile(file);
  }

  return (
    <div className="dashboard-root">
      <div className="dashboard-grid">
        <Sidebar activeSection={activeSection} onSectionChange={setActiveSection} />

        <main className="dashboard-main">
          <TopBar modelReady={modelReady} activeSection={activeSection} />

          <StatsGrid stats={stats} />

          <div className="dashboard-two-col">
            <UploadModule
              mode={mode}
              onModeChange={setMode}
              file={selectedFile}
              onFileSelected={handleFileSelection}
              onScan={runScan}
              uploadProgress={uploadProgress}
              isUploading={isUploading}
              latestResult={latestResult}
              errorMessage={errorMessage}
            />
            <ThreatActivity events={events} />
          </div>

          <EvolutionChart data={evolutionData} />
        </main>
      </div>
    </div>
  );
}
