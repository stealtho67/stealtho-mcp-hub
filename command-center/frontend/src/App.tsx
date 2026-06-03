import { Routes, Route } from "react-router-dom";
import Sidebar from "@/components/Sidebar";
import TopBar from "@/components/TopBar";
import Dashboard from "@/pages/Dashboard";
import Agents from "@/pages/Agents";
import Servers from "@/pages/Servers";
import Tasks from "@/pages/Tasks";
import Workflows from "@/pages/Workflows";
import Logs from "@/pages/Logs";
import Approvals from "@/pages/Approvals";
import Map from "@/pages/Map";
import Reports from "@/pages/Reports";
import ToolRegistry from "@/pages/ToolRegistry";
import Settings from "@/pages/Settings";
import { useState } from "react";

export default function App() {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  return (
    <div className="flex h-screen overflow-hidden bg-stealtho-dark">
      <Sidebar
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed(!sidebarCollapsed)}
      />
      <div className="flex flex-1 flex-col overflow-hidden">
        <TopBar />
        <main className="flex-1 overflow-y-auto p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/agents" element={<Agents />} />
            <Route path="/servers" element={<Servers />} />
            <Route path="/tasks" element={<Tasks />} />
            <Route path="/workflows" element={<Workflows />} />
            <Route path="/logs" element={<Logs />} />
            <Route path="/approvals" element={<Approvals />} />
            <Route path="/map" element={<Map />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/tools" element={<ToolRegistry />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}
